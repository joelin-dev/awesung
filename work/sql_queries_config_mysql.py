# ========== MySQL查詢配置文件 ==========
import os
from dotenv import load_dotenv

load_dotenv()

# ========== 資料處理配置 ==========
# 時間過濾配置
TIME_FILTER_CONFIG = {
    'enabled': False,  # 是否啟用時間過濾 - 用戶要求停用
    'max_filter_days': 3,  # 最大過濾天數
    'min_filter_days': 1,  # 最小過濾天數
    'max_removal_rate': 0.3,  # 最大允許移除資料比例 (30%)
    'auto_adjust': True,  # 是否自動調整過濾條件
}

# 主要數據提取查詢 (用戶的複雜查詢)
MAIN_DATA_QUERY = """
WITH t AS (
    SELECT 
        t2.customer_name,
        CASE 
            WHEN t2.customer_name = 'awesung' THEN (
                SELECT c.customer_company_name 
                FROM awe_yc_wms2.customer c 
                WHERE c.customer_code = SUBSTRING_INDEX(t1.customer_no, '-', 1))
            ELSE t2.customer_name
        END AS 客人,
        CASE t1.status
            WHEN 0 THEN '草稿'
            WHEN 1 THEN '已生成'
            WHEN 2 THEN '作废'
            WHEN 3 THEN '退款'
            WHEN 4 THEN '下单中'
            WHEN 5 THEN '下单失败'
            WHEN 88 THEN '已交运'
            WHEN 13 THEN '已妥投'
            ELSE CONCAT(t1.status, '')
        END AS order_status,
        CASE
            WHEN UPPER(t1.signature_service) IS NULL OR UPPER(t1.signature_service) IN ('', ' ', 'NO')
                THEN 'No signature'
            WHEN UPPER(t1.signature_service) IN ('ADULT') THEN 'Adult signature'
            WHEN UPPER(t1.signature_service) IN ('DIRECT') THEN 'Direct signature'
            WHEN UPPER(t1.signature_service) IN ('INDIRECT') THEN 'Indirect signature'
            ELSE 'other'
        END AS signature_service,
        t3.server_no AS trk,
        t1.server_no AS master_trk,
        CASE
            WHEN t1.box_count = 1 THEN '一件'
            WHEN t1.box_count > 1 THEN '多件'
            ELSE '未知'
        END AS package_type,
        t1.pay_time,
        DATE_FORMAT(t1.pay_time, '%Y/%m/%d') AS pay_time_fmt,
        TIMESTAMPDIFF(HOUR, pay_time, online_date) AS online_hours,
        TIMESTAMPDIFF(HOUR, pay_time, sign_date) AS sign_hours,
        online_date,
        sign_date,
        DATE_FORMAT(online_date, '%Y/%m/%d') AS online_date_fmt,
        DATE_FORMAT(DATE_ADD(online_date, INTERVAL 1 DAY), '%Y/%m/%d') AS online_date_plus_one_fmt,
        DATE_FORMAT(sign_date, '%Y/%m/%d') AS sign_date_fmt,
        oocs.consignee_name,
        oocs.shipper_name,
        t1.customer_no,
        t1.box_count,
        t1.total_price,
        t1.insurance_value,
        t1.insurance_currency_code,
  		bi.expense_amount insurance_amount,
        t4.name,
        t3.server_no,
        t3.box_weight,
        t3.box_length,
        t3.box_width,
        t3.box_height,
        t1.declared_value,
         (t3.box_length * t3.box_width * t3.box_height) / 1728 AS box_volume_cbft,
        CASE t4.weight_size_unit
            WHEN 1 THEN '公制(cm|kg)'
            WHEN 2 THEN '英制(in|lb)'
            ELSE CONCAT(t4.weight_size_unit, '')
        END AS weight_size_unit,
        t3.box_quantity,
        t3.label_url,
        t3.goods_name_en,
        t3.hs_code,
        CASE t1.address_type
            WHEN 0 THEN 'Business address'
            WHEN 1 THEN 'Home address'
            ELSE 'unknown'
        END AS address_type,
        oocs.consignee_state_or_province,
        oocs.consignee_city,
        oocs.consignee_post_code,
        oocs.consignee_address1,
        oocs.consignee_address2,
        oocs.consignee_house_number,
        oocs.consignee_phone,
        oocs.shipper_state_or_province,
        oocs.shipper_city,
        CAST(oocs.shipper_post_code AS CHAR) AS shipper_post_code,
        oocs.shipper_address1,
        oocs.shipper_address2,
  		oocs.shipper_phone,
        -- ✅ 三次投遞時間點
        xtrd.first_attempt_time,
        xtrd.second_attempt_time,
        xtrd.third_attempt_time,
        xtrd.exception_count,
        xtrd.last_attempt_time,
        xtrd.duration_minutes,

        -- ✅ 投遞嘗試時間間隔欄位（單位：小時）
        CASE 
            WHEN IF(xtrd.record_id IS NULL, '成功', '不成功') = '成功'
              THEN TIMESTAMPDIFF(HOUR, online_date, sign_date)
            ELSE TIMESTAMPDIFF(HOUR, online_date, xtrd.first_attempt_time)
        END AS first_attempt_gap,

        CASE
            WHEN xtrd.first_attempt_time IS NOT NULL AND xtrd.second_attempt_time IS NOT NULL
              THEN TIMESTAMPDIFF(HOUR, xtrd.first_attempt_time, xtrd.second_attempt_time)
            WHEN xtrd.first_attempt_time IS NOT NULL AND xtrd.second_attempt_time IS NULL AND t1.status = 13
              THEN TIMESTAMPDIFF(HOUR, xtrd.first_attempt_time, sign_date)
            ELSE NULL
        END AS second_attempt_gap,

        CASE
            WHEN xtrd.second_attempt_time IS NOT NULL AND xtrd.third_attempt_time IS NOT NULL
              THEN TIMESTAMPDIFF(HOUR, xtrd.second_attempt_time, xtrd.third_attempt_time)
            WHEN xtrd.second_attempt_time IS NOT NULL AND xtrd.third_attempt_time IS NULL AND t1.status = 13
              THEN TIMESTAMPDIFF(HOUR, xtrd.second_attempt_time, sign_date)
            ELSE NULL
        END AS third_attempt_gap,

        CASE 
            WHEN t1.status = 13
              THEN TIMESTAMPDIFF(HOUR, online_date, sign_date)
            ELSE NULL
        END AS final_delivery_gap,

        CASE
            WHEN t1.status IN (1, 13, 88) THEN '正常单'
            ELSE '异常单'
        END AS order_valid,
        IF(xtrd.record_id IS NULL, '成功', '不成功') AS 首次投递成功率,
        DATE_FORMAT(IF(xtr.online_date < t1.pay_time, t1.pay_time, xtr.online_date), '%Y/%m/%d') AS pscan时间戳_fmt,
        
        CASE
            WHEN GREATEST(box_length, box_width, box_height) <= 48
                 AND box_length + 2 * (box_width + box_height) <= 105
                 AND box_weight <= 50 THEN 'STD'
            WHEN GREATEST(box_length, box_width, box_height) < 96 
                AND box_length + 2 * (box_width + box_height) < 130 
                AND box_weight < 90 THEN 'AH'
            WHEN GREATEST(box_length, box_width, box_height) < 109 
                AND box_length + 2 * (box_width + box_height) < 165 
                AND box_weight < 150 THEN 'OS'
            WHEN GREATEST(box_length, box_width, box_height) < 96 
                AND box_width < 60 
                AND box_height < 80 
                AND box_weight < 500 THEN 'OM'
            ELSE 'OTHERS'
        END AS 货型,
        -- ✅ 定義 pscan時間戳
        IF(xtr.online_date < t1.pay_time, t1.pay_time, xtr.online_date) AS pscan时间戳,

        -- ✅ 以 pscan时间戳 為基準的分類
        CASE
            WHEN DATE(IF(xtr.online_date < t1.pay_time, t1.pay_time, xtr.online_date)) = CURRENT_DATE() THEN '今天'
            WHEN DATE(IF(xtr.online_date < t1.pay_time, t1.pay_time, xtr.online_date)) 
                 BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 8 DAY) 
                     AND DATE_SUB(CURRENT_DATE(), INTERVAL 2 DAY) THEN '这周'
            WHEN DATE(IF(xtr.online_date < t1.pay_time, t1.pay_time, xtr.online_date)) 
                 BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 15 DAY) 
                     AND DATE_SUB(CURRENT_DATE(), INTERVAL 9 DAY) THEN '上周'
            WHEN DATE(IF(xtr.online_date < t1.pay_time, t1.pay_time, xtr.online_date)) 
                 BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 22 DAY) 
                     AND DATE_SUB(CURRENT_DATE(), INTERVAL 16 DAY) THEN '上上周'
            WHEN DATE(IF(xtr.online_date < t1.pay_time, t1.pay_time, xtr.online_date)) 
                 BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 29 DAY) 
                     AND DATE_SUB(CURRENT_DATE(), INTERVAL 23 DAY) THEN '上上上周'
            ELSE '其他'
        END AS 过去7天_pscan,
        
        -- ✅ 以 pay_time时间戳 為基準的分類
        CASE
    		WHEN DATE(pay_time) = CURRENT_DATE() THEN '今天'
    		WHEN DATE(pay_time) BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 8 DAY) AND DATE_SUB(CURRENT_DATE(), INTERVAL 2 DAY) THEN '这周'
    		WHEN DATE(pay_time) BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 15 DAY) AND DATE_SUB(CURRENT_DATE(), INTERVAL 9 DAY) THEN '上周'
    		WHEN DATE(pay_time) BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 22 DAY) AND DATE_SUB(CURRENT_DATE(), INTERVAL 16 DAY) THEN '上上周'
    		WHEN DATE(pay_time) BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 29 DAY) AND DATE_SUB(CURRENT_DATE(), INTERVAL 23 DAY) THEN '上上上周'
    		ELSE '其他'
  			END AS 过去7天_pay_time,

        -- ✅ sign_date 分類
        CASE
    		WHEN DATE(sign_date) = CURRENT_DATE() THEN '今天'
    		WHEN DATE(sign_date) BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 8 DAY) AND DATE_SUB(CURRENT_DATE(), INTERVAL 2 DAY) THEN '这周'
    		WHEN DATE(sign_date) BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 15 DAY) AND DATE_SUB(CURRENT_DATE(), INTERVAL 9 DAY) THEN '上周'
    		WHEN DATE(sign_date) BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 22 DAY) AND DATE_SUB(CURRENT_DATE(), INTERVAL 16 DAY) THEN '上上周'
    		WHEN DATE(sign_date) BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 29 DAY) AND DATE_SUB(CURRENT_DATE(), INTERVAL 23 DAY) THEN '上上上周'
    		ELSE '其他'
  			END AS 过去7天_sign_date,
        DATE_SUB(DATE(pay_time), INTERVAL WEEKDAY(pay_time) DAY) AS 周一日期,
        -- 新增仓库列
        CASE 
    -- 优先级1: 按地址前缀匹配（不区分大小写）
   			 WHEN UPPER(LEFT(oocs.shipper_address1, LENGTH('1 Broadway'))) = UPPER('1 Broadway') THEN 'EWR'
    		 WHEN UPPER(LEFT(oocs.shipper_address1, LENGTH('11010 Juniper'))) = UPPER('11010 Juniper') THEN 'LAX'
  			  WHEN UPPER(LEFT(oocs.shipper_address1, LENGTH('4600 Underwood'))) = UPPER('4600 Underwood') THEN 'HOU'

    -- 优先级2: 按州/省分类（原有逻辑保持不变）
   			 WHEN UPPER(oocs.shipper_state_or_province) = 'CA' THEN 'CA Other WH'
  			  WHEN UPPER(oocs.shipper_state_or_province) IN ('NJ', 'NY', 'PA') THEN 'NJ Other WH'
 		    	WHEN UPPER(oocs.shipper_state_or_province) = 'TX' THEN 'TX Other WH'    
    -- 默认分类
    ELSE 'Other WH'
END AS 仓库,
        CASE t1.status
            WHEN 13 THEN 1
            ELSE 0
        END AS 妥投,
        
        CASE t1.status
            WHEN 88 THEN 1
            ELSE 0
        END AS 已交运,
        CASE
    -- LAX, ONT, CA Other WH（太平洋時間）
    WHEN 
        UPPER(LEFT(oocs.shipper_address1, LENGTH('11010 Juniper'))) = UPPER('11010 Juniper') 
        OR UPPER(oocs.shipper_state_or_province) = 'CA' 
    THEN
        CASE 
            WHEN DATE_FORMAT(pay_time, '%m-%d') BETWEEN '03-08' AND '11-01' THEN DATE_SUB(pay_time, INTERVAL 15 HOUR)
            ELSE DATE_SUB(pay_time, INTERVAL 16 HOUR)
        END

    -- EWR, PHL, NJ Other WH（東部時間）
    WHEN 
        UPPER(LEFT(oocs.shipper_address1, LENGTH('1 Broadway'))) = UPPER('1 Broadway')
        OR UPPER(oocs.shipper_state_or_province) IN ('NJ', 'NY', 'PA')
    THEN
        CASE 
            WHEN DATE_FORMAT(pay_time, '%m-%d') BETWEEN '03-08' AND '11-01' THEN DATE_SUB(pay_time, INTERVAL 12 HOUR)
            ELSE DATE_SUB(pay_time, INTERVAL 13 HOUR)
        END

    -- HOU, TX Other WH（中部時間）
    WHEN 
        UPPER(LEFT(oocs.shipper_address1, LENGTH('4600 Underwood'))) = UPPER('4600 Underwood') 
        OR UPPER(oocs.shipper_state_or_province) = 'TX' 
    THEN
        CASE 
            WHEN DATE_FORMAT(pay_time, '%m-%d') BETWEEN '03-08' AND '11-01' THEN DATE_SUB(pay_time, INTERVAL 13 HOUR)
            ELSE DATE_SUB(pay_time, INTERVAL 14 HOUR)
        END

    -- 其他未知地區：不做轉換
    ELSE pay_time
END AS pay_time_local,

CASE
    -- 加州倉庫（Pacific Time）
    WHEN 
        UPPER(LEFT(oocs.shipper_address1, LENGTH('11010 Juniper'))) = UPPER('11010 Juniper') 
        OR UPPER(oocs.shipper_state_or_province) = 'CA'
    THEN
        CASE 
            WHEN DATE_FORMAT(online_date, '%m-%d') BETWEEN '03-08' AND '11-01' 
                THEN DATE_SUB(online_date, INTERVAL 15 HOUR)
            ELSE DATE_SUB(online_date, INTERVAL 16 HOUR)
        END

    -- 紐澤西/賓州倉庫（Eastern Time）
    WHEN 
        UPPER(LEFT(oocs.shipper_address1, LENGTH('1 Broadway'))) = UPPER('1 Broadway') 
        OR UPPER(oocs.shipper_state_or_province) IN ('NJ', 'NY', 'PA')
    THEN
        CASE 
            WHEN DATE_FORMAT(online_date, '%m-%d') BETWEEN '03-08' AND '11-01' 
                THEN DATE_SUB(online_date, INTERVAL 12 HOUR)
            ELSE DATE_SUB(online_date, INTERVAL 13 HOUR)
        END

    -- 德州倉庫（Central Time）
    WHEN 
        UPPER(LEFT(oocs.shipper_address1, LENGTH('4600 Underwood'))) = UPPER('4600 Underwood') 
        OR UPPER(oocs.shipper_state_or_province) = 'TX'
    THEN
        CASE 
            WHEN DATE_FORMAT(online_date, '%m-%d') BETWEEN '03-08' AND '11-01' 
                THEN DATE_SUB(online_date, INTERVAL 13 HOUR)
            ELSE DATE_SUB(online_date, INTERVAL 14 HOUR)
        END

    ELSE online_date
END AS online_time_local,

CASE
    -- 加州倉庫（Pacific Time）
    WHEN 
        UPPER(LEFT(oocs.shipper_address1, LENGTH('11010 Juniper'))) = UPPER('11010 Juniper') 
        OR UPPER(oocs.shipper_state_or_province) = 'CA'
    THEN
        CASE 
            WHEN DATE_FORMAT(sign_date, '%m-%d') BETWEEN '03-08' AND '11-01' 
                THEN DATE_SUB(sign_date, INTERVAL 15 HOUR)
            ELSE DATE_SUB(sign_date, INTERVAL 16 HOUR)
        END

    -- 紐澤西/賓州倉庫（Eastern Time）
    WHEN 
        UPPER(LEFT(oocs.shipper_address1, LENGTH('1 Broadway'))) = UPPER('1 Broadway') 
        OR UPPER(oocs.shipper_state_or_province) IN ('NJ', 'NY', 'PA')
    THEN
        CASE 
            WHEN DATE_FORMAT(sign_date, '%m-%d') BETWEEN '03-08' AND '11-01' 
                THEN DATE_SUB(sign_date, INTERVAL 12 HOUR)
            ELSE DATE_SUB(sign_date, INTERVAL 13 HOUR)
        END

    -- 德州倉庫（Central Time）
    WHEN 
        UPPER(LEFT(oocs.shipper_address1, LENGTH('4600 Underwood'))) = UPPER('4600 Underwood') 
        OR UPPER(oocs.shipper_state_or_province) = 'TX'
    THEN
        CASE 
            WHEN DATE_FORMAT(sign_date, '%m-%d') BETWEEN '03-08' AND '11-01' 
                THEN DATE_SUB(sign_date, INTERVAL 13 HOUR)
            ELSE DATE_SUB(sign_date, INTERVAL 14 HOUR)
        END

    ELSE sign_date
END AS sign_date_local
        
    FROM alpaca.ord_order t1
    LEFT JOIN alpaca.oms_user t2 ON t1.customer_id = t2.id
    LEFT JOIN alpaca.ord_order_box t3 ON t1.id = t3.order_id
    LEFT JOIN alpaca.pro_product t4 ON t1.product_id = t4.id
    LEFT JOIN alpaca.ord_order_consignee_shipper oocs ON t3.order_id = oocs.order_id
    LEFT JOIN tms_xmiles.tk_track_record xtr ON xtr.track_no = t3.server_no
    LEFT JOIN (
    SELECT 
        record_id,
        MAX(CASE WHEN rn = 1 THEN track_time END) AS first_attempt_time,
        MAX(CASE WHEN rn = 2 THEN track_time END) AS second_attempt_time,
        MAX(CASE WHEN rn = 3 THEN track_time END) AS third_attempt_time,
        MAX(track_time) AS last_attempt_time,
        TIMESTAMPDIFF(MINUTE, MIN(track_time), MAX(track_time)) AS duration_minutes,
        COUNT(*) AS exception_count
    FROM (
        SELECT 
            record_id,
            track_time,
            ROW_NUMBER() OVER (PARTITION BY record_id ORDER BY track_time ASC) AS rn
        FROM tms_xmiles.tk_track_record_detail
        WHERE status = '20'
    ) ranked_attempts
    GROUP BY record_id
) xtrd ON xtrd.record_id = xtr.id

  	LEFT JOIN alpaca.bil_income bi ON t1.id = bi.order_id AND bi.expense_type='Z1'
    WHERE (UPPER(t1.server_no) LIKE 'XM%' OR UPPER(t1.server_no) LIKE 'FA%')
    AND t2.customer_name NOT LIKE '%测试%'
    AND t1.pay_time >= DATE_ADD(NOW(), INTERVAL -30 DAY)
),

numbers AS (
  SELECT 
    units.i + tens.i * 10 + hundreds.i * 100 AS num
  FROM 
    (SELECT 0 AS i UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 
     UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) units,
    (SELECT 0 AS i UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 
     UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) tens,
    (SELECT 0 AS i UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 
     UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) hundreds
),
calendar_table AS (
  SELECT DATE_SUB(CURRENT_DATE(), INTERVAL num DAY) AS calendar_date
  FROM numbers
  WHERE num <= 730
)

, delivery_days AS (
  SELECT
    t.trk AS order_id,
    cal.calendar_date,
    WEEKDAY(cal.calendar_date) AS weekday
  FROM t
  JOIN calendar_table cal ON cal.calendar_date BETWEEN DATE(t.online_date) AND DATE(t.sign_date)
)
, sundays AS (
  SELECT order_id, COUNT(*) AS sundays
  FROM delivery_days
  WHERE weekday = 6
  GROUP BY order_id
)

, online_days AS (
  SELECT
    t.trk AS order_id,
    cal.calendar_date,
    WEEKDAY(cal.calendar_date) AS weekday
  FROM t
  JOIN calendar_table cal ON cal.calendar_date BETWEEN DATE(t.pay_time) AND DATE(t.online_date)
)
, saturdays AS (
  SELECT order_id, COUNT(*) AS saturdays
  FROM online_days
  WHERE weekday = 5
  GROUP BY order_id
)

SELECT t.*,


CASE
    WHEN order_status IN ('草稿', '作废', '退款', '下单中', '下单失败') THEN '其他'
    WHEN `仓库` LIKE '%Other WH%' THEN -- 非标准仓库逻辑
        CASE order_status
            WHEN '已生成' THEN
                CASE
                    WHEN CONVERT_TZ(pay_time, '+08:00', 
                        CASE 
                            WHEN `仓库` LIKE '%CA%' THEN 'America/Los_Angeles'
                            WHEN `仓库` LIKE '%NJ%' THEN 'America/New_York'
                            WHEN `仓库` LIKE '%TX%' THEN 'America/Chicago'

                            ELSE '+08:00'
                        END) < 
                        DATE_FORMAT(
                            CONVERT_TZ(NOW(), '+08:00', 
                                CASE 
                                    WHEN `仓库` LIKE '%CA%' THEN 'America/Los_Angeles'
                                    WHEN `仓库` LIKE '%NJ%' THEN 'America/New_York'
                                    WHEN `仓库` LIKE '%TX%' THEN 'America/Chicago'
                                    ELSE '+08:00'
                                END) - INTERVAL 1 DAY, 
                            '%Y-%m-%d 14:30:00'
                        ) THEN '超时需提货'
                    WHEN CONVERT_TZ(pay_time, '+08:00', 
                        CASE 
                            WHEN `仓库` LIKE '%CA%' THEN 'America/Los_Angeles'
                            WHEN `仓库` LIKE '%NJ%' THEN 'America/New_York'
                            WHEN `仓库` LIKE '%TX%' THEN 'America/Chicago'
                            ELSE '+08:00'
                        END) BETWEEN 
                        DATE_FORMAT(
                            CONVERT_TZ(NOW(), '+08:00', 
                                CASE 
                                    WHEN `仓库` LIKE '%CA%' THEN 'America/Los_Angeles'
                                    WHEN `仓库` LIKE '%NJ%' THEN 'America/New_York'
                                    WHEN `仓库` LIKE '%TX%' THEN 'America/Chicago'
                                    ELSE '+08:00'
                                END) - INTERVAL 1 DAY, 
                            '%Y-%m-%d 14:30:00'
                        ) AND 
                        DATE_FORMAT(
                            CONVERT_TZ(NOW(), '+08:00', 
                                CASE 
                                    WHEN `仓库` LIKE '%CA%' THEN 'America/Los_Angeles'
                                    WHEN `仓库` LIKE '%NJ%' THEN 'America/New_York'
                                    WHEN `仓库` LIKE '%TX%' THEN 'America/Chicago'
                                    ELSE '+08:00'
                                END), 
                            '%Y-%m-%d 14:30:00'
                        ) THEN '需提货'
                    ELSE '新订单需提货'
                END
            WHEN '已交运' THEN
                CASE
                    WHEN CONVERT_TZ(pay_time, '+08:00', 
                        CASE 
                            WHEN `仓库` LIKE '%CA%' THEN 'America/Los_Angeles'
                            WHEN `仓库` LIKE '%NJ%' THEN 'America/New_York'
                            WHEN `仓库` LIKE '%TX%' THEN 'America/Chicago'
                            ELSE '+08:00'
                        END) < 
                        DATE_FORMAT(
                            CONVERT_TZ(NOW(), '+08:00', 
                                CASE 
                                    WHEN `仓库` LIKE '%CA%' THEN 'America/Los_Angeles'
                                    WHEN `仓库` LIKE '%NJ%' THEN 'America/New_York'
                                    WHEN `仓库` LIKE '%TX%' THEN 'America/Chicago'
                                    ELSE '+08:00'
                                END) - INTERVAL 3 DAY, 
                            '%Y-%m-%d 14:30:00'
                        ) AND `首次投递成功率` = '成功' THEN '超时'
                    WHEN CONVERT_TZ(pay_time, '+08:00', 
                        CASE 
                            WHEN `仓库` LIKE '%CA%' THEN 'America/Los_Angeles'
                            WHEN `仓库` LIKE '%NJ%' THEN 'America/New_York'
                            WHEN `仓库` LIKE '%TX%' THEN 'America/Chicago'
                            ELSE '+08:00'
                        END) BETWEEN 
                        DATE_FORMAT(
                            CONVERT_TZ(NOW(), '+08:00', 
                                CASE 
                                    WHEN `仓库` LIKE '%CA%' THEN 'America/Los_Angeles'
                                    WHEN `仓库` LIKE '%NJ%' THEN 'America/New_York'
                                    WHEN `仓库` LIKE '%TX%' THEN 'America/Chicago'
                                    ELSE '+08:00'
                                END) - INTERVAL 3 DAY, 
                            '%Y-%m-%d 14:30:00'
                        ) AND 
                        DATE_FORMAT(
                            CONVERT_TZ(NOW(), '+08:00', 
                                CASE 
                                    WHEN `仓库` LIKE '%CA%' THEN 'America/Los_Angeles'
                                    WHEN `仓库` LIKE '%NJ%' THEN 'America/New_York'
                                    WHEN `仓库` LIKE '%TX%' THEN 'America/Chicago'
                                    ELSE '+08:00'
                                END), 
                            '%Y-%m-%d 09:00:00'
                        ) OR `首次投递成功率` = '不成功' THEN '需投递'
                    ELSE '新订单'
                END
            ELSE '其他'
        END
    ELSE -- 标准仓库逻辑
        CASE
            WHEN order_status IN ('已生成', '已交运') THEN
                CASE
                    WHEN CONVERT_TZ(pay_time, '+08:00', 
                        CASE 
                            WHEN `仓库` = 'LAX' THEN 'America/Los_Angeles'
                            WHEN `仓库` = 'EWR' THEN 'America/New_York'
                            WHEN `仓库` = 'HOU' THEN 'America/Chicago'
                            ELSE '+08:00'
                        END) < 
                        DATE_FORMAT(
                            CONVERT_TZ(NOW(), '+08:00', 
                                CASE 
                                    WHEN `仓库` = 'LAX' THEN 'America/Los_Angeles'
                                    WHEN `仓库` = 'EWV' THEN 'America/New_York'
                                    WHEN `仓库` = 'HOU' THEN 'America/Chicago'
                                    ELSE '+08:00'
                                END) - INTERVAL 3 DAY, 
                            '%Y-%m-%d 09:00:00'
                        ) AND `首次投递成功率` = '成功' THEN '超时'
                    WHEN CONVERT_TZ(pay_time, '+08:00', 
                        CASE 
                            WHEN `仓库` = 'LAX' THEN 'America/Los_Angeles'
                            WHEN `仓库` = 'EWR' THEN 'America/New_York'
                            WHEN `仓库` = 'HOU' THEN 'America/Chicago'
                            ELSE '+08:00'
                        END) BETWEEN 
                        DATE_FORMAT(
                            CONVERT_TZ(NOW(), '+08:00', 
                                CASE 
                                    WHEN `仓库` = 'LAX' THEN 'America/Los_Angeles'
                                    WHEN `仓库` = 'EWR' THEN 'America/New_York'
                                    WHEN `仓库` = 'HOU' THEN 'America/Chicago'
                                    ELSE '+08:00'
                                END) - INTERVAL 3 DAY, 
                            '%Y-%m-%d 09:00:00'
                        ) AND 
                        DATE_FORMAT(
                            CONVERT_TZ(NOW(), '+08:00', 
                                CASE 
                                    WHEN `仓库` = 'LAX' THEN 'America/Los_Angeles'
                                    WHEN `仓库` = 'EWR' THEN 'America/New_York'
                                    WHEN `仓库` = 'HOU' THEN 'America/Chicago'
                                    ELSE '+08:00'
                                END), 
                            '%Y-%m-%d 09:00:00'
                        ) OR `首次投递成功率` = '不成功' THEN '需投递'
                    ELSE '新订单'
                END
            ELSE '其他'
        END
END AS operation_status,

    CASE 
      WHEN t.online_date IS NULL OR t.online_date < t.pay_time THEN '未上网'
      WHEN DATE(t.sign_date) = DATE(t.online_date) AND WEEKDAY(t.online_date) != 6 THEN '第0天'
      WHEN WEEKDAY(t.online_date) = 6 AND DATEDIFF(DATE(t.sign_date), DATE(t.online_date)) = 1 THEN '第0天'
      WHEN WEEKDAY(t.online_date) = 5 AND WEEKDAY(t.sign_date) = 6 AND DATEDIFF(DATE(t.sign_date), DATE(t.online_date)) = 1 THEN '第1天'
      ELSE
CASE 
  WHEN DATEDIFF(DATE(t.sign_date), DATE(t.online_date)) - IFNULL(sc.sundays, 0) - CASE WHEN WEEKDAY(t.online_date) = 6 THEN 1 ELSE 0 END = 1 THEN '第1天'
  WHEN DATEDIFF(DATE(t.sign_date), DATE(t.online_date)) - IFNULL(sc.sundays, 0) - CASE WHEN WEEKDAY(t.online_date) = 6 THEN 1 ELSE 0 END = 2 THEN '第2天'
  WHEN DATEDIFF(DATE(t.sign_date), DATE(t.online_date)) - IFNULL(sc.sundays, 0) - CASE WHEN WEEKDAY(t.online_date) = 6 THEN 1 ELSE 0 END = 3 THEN '第3天'
  WHEN DATEDIFF(DATE(t.sign_date), DATE(t.online_date)) - IFNULL(sc.sundays, 0) - CASE WHEN WEEKDAY(t.online_date) = 6 THEN 1 ELSE 0 END = 4 THEN '第4天'
  WHEN DATEDIFF(DATE(t.sign_date), DATE(t.online_date)) - IFNULL(sc.sundays, 0) - CASE WHEN WEEKDAY(t.online_date) = 6 THEN 1 ELSE 0 END = 5 THEN '第5天'
  WHEN DATEDIFF(DATE(t.sign_date), DATE(t.online_date)) - IFNULL(sc.sundays, 0) - CASE WHEN WEEKDAY(t.online_date) = 6 THEN 1 ELSE 0 END = 6 THEN '第6天'
  ELSE '第7天以上'
END
END AS 投递SLA,

CASE
  WHEN online_time_local < pay_time_local THEN '未上网'

  WHEN TIMESTAMPDIFF(
         MINUTE,
         TIMESTAMP(
           CASE 
             WHEN TIME(pay_time_local) < '05:00:00'
               THEN DATE_SUB(DATE(pay_time_local), INTERVAL 1 DAY)
             ELSE DATE(pay_time_local)
           END,
           '05:00:00'
         ),
         online_time_local
       ) <= 2580 THEN '第0天'        -- 43h

  WHEN TIMESTAMPDIFF(MINUTE,
         TIMESTAMP(
           CASE 
             WHEN TIME(pay_time_local) < '05:00:00'
               THEN DATE_SUB(DATE(pay_time_local), INTERVAL 1 DAY)
             ELSE DATE(pay_time_local)
           END,
           '05:00:00'
         ),
         online_time_local
       ) <= 4020 THEN '第1天'        -- 67h

  WHEN TIMESTAMPDIFF(MINUTE,
         TIMESTAMP(
           CASE 
             WHEN TIME(pay_time_local) < '05:00:00'
               THEN DATE_SUB(DATE(pay_time_local), INTERVAL 1 DAY)
             ELSE DATE(pay_time_local)
           END,
           '05:00:00'
         ),
         online_time_local
       ) <= 5460 THEN '第2天'        -- 91h

  WHEN TIMESTAMPDIFF(MINUTE,
         TIMESTAMP(
           CASE 
             WHEN TIME(pay_time_local) < '05:00:00'
               THEN DATE_SUB(DATE(pay_time_local), INTERVAL 1 DAY)
             ELSE DATE(pay_time_local)
           END,
           '05:00:00'
         ),
         online_time_local
       ) <= 6900 THEN '第3天'        -- 115h

  WHEN TIMESTAMPDIFF(MINUTE,
         TIMESTAMP(
           CASE 
             WHEN TIME(pay_time_local) < '05:00:00'
               THEN DATE_SUB(DATE(pay_time_local), INTERVAL 1 DAY)
             ELSE DATE(pay_time_local)
           END,
           '05:00:00'
         ),
         online_time_local
       ) <= 8340 THEN '第4天'        -- 139h

  WHEN TIMESTAMPDIFF(MINUTE,
         TIMESTAMP(
           CASE 
             WHEN TIME(pay_time_local) < '05:00:00'
               THEN DATE_SUB(DATE(pay_time_local), INTERVAL 1 DAY)
             ELSE DATE(pay_time_local)
           END,
           '05:00:00'
         ),
         online_time_local
       ) <= 9780 THEN '第5天'        -- 163h

  WHEN TIMESTAMPDIFF(MINUTE,
         TIMESTAMP(
           CASE 
             WHEN TIME(pay_time_local) < '05:00:00'
               THEN DATE_SUB(DATE(pay_time_local), INTERVAL 1 DAY)
             ELSE DATE(pay_time_local)
           END,
           '05:00:00'
         ),
         online_time_local
       ) <= 11220 THEN '第6天'       -- 187h

  ELSE '第7天以上'
END AS 上网SLA

FROM t
LEFT JOIN sundays sc ON t.trk = sc.order_id
LEFT JOIN saturdays st ON t.trk = st.order_id
WHERE t.order_status != '退款'
"""

# 客戶統計查詢 (MySQL語法)
CUSTOMER_STATS_QUERY = """
SELECT 
    customer_id as 客人,
    COUNT(*) as total_orders,
    AVG(total_price) as avg_order_value,
    SUM(total_price) as total_revenue,
    AVG(box_count) as avg_box_count,
    COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) as next_day_orders,
    COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) * 100.0 / COUNT(*) as next_day_rate
FROM orders 
WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)
GROUP BY customer_id
HAVING COUNT(*) >= 5
ORDER BY total_orders DESC
"""

# 地址統計查詢 (MySQL語法)
ADDRESS_STATS_QUERY = """
SELECT 
    shipper_state_or_province,
    COUNT(*) as total_orders,
    AVG(total_price) as avg_order_value,
    COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) as next_day_orders,
    COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) * 100.0 / COUNT(*) as next_day_rate
FROM orders 
WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)
AND shipper_state_or_province IS NOT NULL
GROUP BY shipper_state_or_province
ORDER BY total_orders DESC
"""

# 每日統計查詢 (MySQL語法)
DAILY_STATS_QUERY = """
SELECT 
    DATE(pay_time) as order_date,
    COUNT(*) as total_orders,
    AVG(total_price) as avg_order_value,
    COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) as next_day_orders,
    COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) * 100.0 / COUNT(*) as next_day_rate
FROM orders 
WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
GROUP BY DATE(pay_time)
ORDER BY order_date DESC
"""

# 數據質量檢查查詢 (MySQL語法)
DATA_QUALITY_QUERY = """
SELECT 
    'total_orders' as metric,
    COUNT(*) as value
FROM orders 
WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)

UNION ALL

SELECT 
    'unique_customers' as metric,
    COUNT(DISTINCT customer_id) as value
FROM orders 
WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)

UNION ALL

SELECT 
    'missing_pay_time' as metric,
    COUNT(*) as value
FROM orders 
WHERE pay_time IS NULL 
AND pay_time_local >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)

UNION ALL

SELECT 
    'missing_online_date' as metric,
    COUNT(*) as value
FROM orders 
WHERE online_date IS NULL 
AND pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)

UNION ALL

SELECT 
    'negative_prices' as metric,
    COUNT(*) as value
FROM orders 
WHERE total_price < 0 
AND pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)
"""

# MySQL資料庫連接配置 (支援跨資料庫查詢)
DATABASE_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'database': os.getenv('DB_NAME', 'alpaca'),  # 主要資料庫
    'username': os.getenv('DB_USER', 'awedata'),
    'password': os.getenv('DB_PASSWORD', 'password')
}

# MySQL連接ID（用於Airflow MySqlOperator）
MYSQL_CONN_ID = os.getenv('MYSQL_CONN_ID', 'mysql_default')

# 查詢配置
QUERY_CONFIG = {
    'main_data': {
        'query': MAIN_DATA_QUERY,
        'description': '主要訂單數據提取（複雜查詢，包含跨資料庫JOIN和豐富特徵）',
        'expected_columns': [
            'customer_name', '客人', 'order_status', 'signature_service', 'trk', 'master_trk',
            'package_type', 'pay_time', 'pay_time_fmt', 'online_hours', 'sign_hours',
            'online_date', 'sign_date', 'online_date_fmt', 'online_date_plus_one_fmt', 'sign_date_fmt',
            'consignee_name', 'shipper_name', 'customer_no', 'box_count', 'total_price',
            'insurance_value', 'insurance_currency_code', 'insurance_amount', 'name', 'server_no',
            'box_weight', 'box_length', 'box_width', 'box_height', 'declared_value', 'box_volume_cbft',
            'weight_size_unit', 'box_quantity', 'label_url', 'goods_name_en', 'hs_code', 'address_type',
            'consignee_state_or_province', 'consignee_city', 'consignee_post_code', 'consignee_address1',
            'consignee_address2', 'consignee_house_number', 'consignee_phone', 'shipper_state_or_province',
            'shipper_city', 'shipper_post_code', 'shipper_address1', 'shipper_address2', 'shipper_phone',
            'first_attempt_time', 'second_attempt_time', 'third_attempt_time', 'exception_count',
            'last_attempt_time', 'duration_minutes', 'first_attempt_gap', 'second_attempt_gap',
            'third_attempt_gap', 'final_delivery_gap', 'order_valid', '首次投递成功率', 'pscan时间戳_fmt',
            '货型', 'pscan时间戳', '过去7天_pscan', '过去7天_pay_time', '过去7天_sign_date', '周一日期',
            '仓库', '妥投', '已交运', 'pay_time_local', 'online_time_local', 'sign_date_local',
            'operation_status', '投递SLA', '上网SLA'
        ]
    },
    'customer_stats': {
        'query': CUSTOMER_STATS_QUERY,
        'description': '客戶統計數據',
        'expected_columns': [
            '客人', 'total_orders', 'avg_order_value', 'total_revenue',
            'avg_box_count', 'next_day_orders', 'next_day_rate'
        ]
    },
    'address_stats': {
        'query': ADDRESS_STATS_QUERY,
        'description': '地址統計數據',
        'expected_columns': [
            'shipper_state_or_province', 'total_orders', 'avg_order_value',
            'next_day_orders', 'next_day_rate'
        ]
    },
    'daily_stats': {
        'query': DAILY_STATS_QUERY,
        'description': '每日統計數據',
        'expected_columns': [
            'order_date', 'total_orders', 'avg_order_value',
            'next_day_orders', 'next_day_rate'
        ]
    },
    'data_quality': {
        'query': DATA_QUALITY_QUERY,
        'description': '數據質量檢查',
        'expected_columns': ['metric', 'value']
    }
} 