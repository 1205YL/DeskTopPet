-- 示例DDL文件，用于测试Meta Data Workshop

-- 用户表
CREATE TABLE IF NOT EXISTS user_system.user_info (
    user_id BIGINT NOT NULL AUTO_INCREMENT COMMENT '用户ID',
    username VARCHAR(50) NOT NULL COMMENT '用户名',
    email VARCHAR(100) COMMENT '邮箱',
    phone VARCHAR(20) COMMENT '电话号码',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
    status TINYINT DEFAULT 1 COMMENT '状态(0:禁用,1:启用)',
    birth_date DATE COMMENT '出生日期',
    register_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
    last_login_time TIMESTAMP NULL COMMENT '最后登录时间',
    avatar_url VARCHAR(500) COMMENT '头像URL',
    gender TINYINT COMMENT '性别(0:未知,1:男,2:女)',
    description TEXT COMMENT '个人描述',
    balance DECIMAL(15,2) DEFAULT 0.00 COMMENT '账户余额',
    PRIMARY KEY (user_id),
    UNIQUE KEY uk_username (username),
    UNIQUE KEY uk_email (email),
    KEY idx_status (status),
    KEY idx_register_time (register_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户信息表';

-- 商品表
CREATE TABLE IF NOT EXISTS product_system.product_info (
    product_id BIGINT NOT NULL AUTO_INCREMENT COMMENT '商品ID',
    product_code VARCHAR(50) NOT NULL COMMENT '商品编码',
    product_name VARCHAR(200) NOT NULL COMMENT '商品名称',
    category_id INT NOT NULL COMMENT '分类ID',
    brand_id INT COMMENT '品牌ID',
    price DECIMAL(10,2) NOT NULL COMMENT '价格',
    original_price DECIMAL(10,2) COMMENT '原价',
    stock_quantity INT DEFAULT 0 COMMENT '库存数量',
    min_stock INT DEFAULT 0 COMMENT '最小库存',
    weight DECIMAL(8,3) COMMENT '重量(kg)',
    dimensions VARCHAR(100) COMMENT '尺寸',
    description TEXT COMMENT '商品描述',
    specification TEXT COMMENT '规格参数',
    images JSON COMMENT '商品图片JSON数组',
    tags VARCHAR(500) COMMENT '标签',
    status TINYINT DEFAULT 1 COMMENT '状态(0:下架,1:上架)',
    is_featured TINYINT DEFAULT 0 COMMENT '是否推荐',
    sort_order INT DEFAULT 0 COMMENT '排序',
    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (product_id),
    UNIQUE KEY uk_product_code (product_code),
    KEY idx_category (category_id),
    KEY idx_brand (brand_id),
    KEY idx_status (status),
    KEY idx_price (price),
    KEY idx_created_time (created_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='商品信息表';

-- 订单表
CREATE TABLE IF NOT EXISTS order_system.order_info (
    order_id BIGINT NOT NULL AUTO_INCREMENT COMMENT '订单ID',
    order_no VARCHAR(32) NOT NULL COMMENT '订单号',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    order_status TINYINT NOT NULL DEFAULT 1 COMMENT '订单状态(1:待付款,2:已付款,3:已发货,4:已完成,5:已取消)',
    payment_status TINYINT DEFAULT 0 COMMENT '支付状态(0:未支付,1:已支付,2:退款中,3:已退款)',
    payment_method VARCHAR(20) COMMENT '支付方式',
    total_amount DECIMAL(12,2) NOT NULL COMMENT '订单总金额',
    discount_amount DECIMAL(12,2) DEFAULT 0.00 COMMENT '优惠金额',
    shipping_fee DECIMAL(8,2) DEFAULT 0.00 COMMENT '运费',
    actual_amount DECIMAL(12,2) NOT NULL COMMENT '实付金额',
    currency_code VARCHAR(3) DEFAULT 'CNY' COMMENT '货币代码',
    remark VARCHAR(500) COMMENT '备注',
    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    payment_time TIMESTAMP NULL COMMENT '支付时间',
    shipping_time TIMESTAMP NULL COMMENT '发货时间',
    completed_time TIMESTAMP NULL COMMENT '完成时间',
    cancelled_time TIMESTAMP NULL COMMENT '取消时间',
    PRIMARY KEY (order_id),
    UNIQUE KEY uk_order_no (order_no),
    KEY idx_user_id (user_id),
    KEY idx_status (order_status),
    KEY idx_payment_status (payment_status),
    KEY idx_created_time (created_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单信息表';

-- 地址表
CREATE TABLE IF NOT EXISTS user_system.user_address (
    address_id BIGINT NOT NULL AUTO_INCREMENT COMMENT '地址ID',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    receiver_name VARCHAR(50) NOT NULL COMMENT '收货人姓名',
    receiver_phone VARCHAR(20) NOT NULL COMMENT '收货人电话',
    province VARCHAR(50) NOT NULL COMMENT '省份',
    city VARCHAR(50) NOT NULL COMMENT '城市',
    district VARCHAR(50) NOT NULL COMMENT '区县',
    detail_address VARCHAR(200) NOT NULL COMMENT '详细地址',
    postal_code VARCHAR(10) COMMENT '邮政编码',
    is_default TINYINT DEFAULT 0 COMMENT '是否默认地址',
    address_type TINYINT DEFAULT 1 COMMENT '地址类型(1:家庭,2:公司,3:其他)',
    longitude DECIMAL(10,7) COMMENT '经度',
    latitude DECIMAL(10,7) COMMENT '纬度',
    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (address_id),
    KEY idx_user_id (user_id),
    KEY idx_is_default (is_default)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户地址表';

-- 日志表（数据仓库风格）
CREATE TABLE IF NOT EXISTS log_system.user_behavior_log (
    log_id BIGINT NOT NULL COMMENT '日志ID',
    user_id BIGINT COMMENT '用户ID',
    session_id VARCHAR(64) COMMENT '会话ID',
    action_type VARCHAR(50) NOT NULL COMMENT '行为类型',
    page_url VARCHAR(500) COMMENT '页面URL',
    referrer_url VARCHAR(500) COMMENT '来源URL',
    user_agent TEXT COMMENT '用户代理',
    ip_address VARCHAR(45) COMMENT 'IP地址',
    device_type VARCHAR(20) COMMENT '设备类型',
    browser_type VARCHAR(50) COMMENT '浏览器类型',
    os_type VARCHAR(50) COMMENT '操作系统',
    screen_resolution VARCHAR(20) COMMENT '屏幕分辨率',
    event_data JSON COMMENT '事件数据',
    created_timestamp BIGINT NOT NULL COMMENT '创建时间戳',
    log_date DATE NOT NULL COMMENT '日志日期',
    log_hour TINYINT NOT NULL COMMENT '日志小时',
    PRIMARY KEY (log_id, log_date),
    KEY idx_user_id (user_id),
    KEY idx_action_type (action_type),
    KEY idx_log_date (log_date),
    KEY idx_created_timestamp (created_timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户行为日志表'
PARTITION BY RANGE (TO_DAYS(log_date)) (
    PARTITION p202401 VALUES LESS THAN (TO_DAYS('2024-02-01')),
    PARTITION p202402 VALUES LESS THAN (TO_DAYS('2024-03-01')),
    PARTITION p202403 VALUES LESS THAN (TO_DAYS('2024-04-01')),
    PARTITION p_future VALUES LESS THAN MAXVALUE
);