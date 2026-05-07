CREATE DATABASE IF NOT EXISTS drawroi
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE drawroi;

CREATE TABLE IF NOT EXISTS `user` (
  `id`            BIGINT        NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `name`          VARCHAR(100)  NOT NULL,
  `first_name`    VARCHAR(50)   NOT NULL,
  `last_name`     VARCHAR(50)   NOT NULL,
  `email`         VARCHAR(255)  NOT NULL UNIQUE,
  `password_hash` VARCHAR(255)  NOT NULL,
  `avatar_url`    VARCHAR(500)  DEFAULT NULL,
  `created_at`    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at`    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

CREATE TABLE IF NOT EXISTS `api_key` (
  `id`         BIGINT       NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `user_id`    BIGINT       NOT NULL,
  `key_value`  VARCHAR(64)  NOT NULL UNIQUE,
  `name`       VARCHAR(100) NOT NULL DEFAULT 'default',
  `status`     TINYINT      NOT NULL DEFAULT 1,
  `created_at` TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `expires_at` TIMESTAMP    DEFAULT NULL,
  KEY `idx_user_id` (`user_id`),
  CONSTRAINT `fk_api_key_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='API密钥表';

CREATE TABLE IF NOT EXISTS `model` (
  `id`            BIGINT       NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `name`          VARCHAR(50)  NOT NULL UNIQUE,
  `description`   VARCHAR(255) DEFAULT NULL,
  `endpoint_url`  VARCHAR(500) NOT NULL,
  `version`       VARCHAR(20)  NOT NULL DEFAULT '1.0',
  `status`        TINYINT      NOT NULL DEFAULT 1,
  `batch_size`    INT          NOT NULL DEFAULT 2,
  `created_at`    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at`    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI模型表';

CREATE TABLE IF NOT EXISTS `task` (
  `id`              BIGINT                    NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `user_id`         BIGINT                    NOT NULL,
  `model_id`        BIGINT                    NOT NULL,
  `name`            VARCHAR(255)              NOT NULL,
  `task_type`       ENUM('single', 'batch')   NOT NULL,
  `total_count`     INT                       NOT NULL DEFAULT 1,
  `processed_count` INT                       NOT NULL DEFAULT 0,
  `status`          TINYINT                   NOT NULL DEFAULT 0 COMMENT '0=待处理, 1=处理中, 2=已完成, 3=失败',
  `created_at`      TIMESTAMP                 NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `completed_at`    TIMESTAMP                 DEFAULT NULL,
  KEY `idx_user_id` (`user_id`),
  KEY `idx_status` (`status`),
  KEY `idx_created_at` (`created_at`),
  CONSTRAINT `fk_task_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_task_model` FOREIGN KEY (`model_id`) REFERENCES `model` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='检测任务表';

CREATE TABLE IF NOT EXISTS `task_detail` (
  `id`                 BIGINT       NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `task_id`            BIGINT       NOT NULL,
  `name`               VARCHAR(255) NOT NULL,
  `opt_image_url`      VARCHAR(500) NOT NULL,
  `sar_image_url`      VARCHAR(500) NOT NULL,
  `result_url`         VARCHAR(500) DEFAULT NULL,
  `result_heatmap_url` VARCHAR(500) DEFAULT NULL,
  `status`             TINYINT      NOT NULL DEFAULT 0 COMMENT '0=待处理, 1=处理中, 2=已完成, 3=失败',
  `error_message`      VARCHAR(1000) DEFAULT NULL,
  `created_at`         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `completed_at`       TIMESTAMP    DEFAULT NULL,
  KEY `idx_task_id` (`task_id`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_detail_task` FOREIGN KEY (`task_id`) REFERENCES `task` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='任务明细表';

CREATE TABLE IF NOT EXISTS `admin_user` (
  `id`            BIGINT        NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `name`          VARCHAR(100)  NOT NULL,
  `email`         VARCHAR(255)  NOT NULL UNIQUE,
  `password_hash` VARCHAR(255)  NOT NULL,
  `avatar_url`    VARCHAR(500)  DEFAULT NULL,
  `enabled`       TINYINT       NOT NULL DEFAULT 1 COMMENT '0=禁用, 1=启用',
  `created_at`    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at`    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='管理员用户表';

CREATE TABLE IF NOT EXISTS `task_detail_mark` (
  `id`              BIGINT       NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `task_detail_id`  BIGINT       NOT NULL,
  `task_id`         BIGINT       NOT NULL,
  `marked_by`       BIGINT       NOT NULL COMMENT '管理员用户ID',
  `remark`          VARCHAR(500) DEFAULT NULL COMMENT '标记备注',
  `created_at`      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_task_detail_id` (`task_detail_id`),
  KEY `idx_task_id` (`task_id`),
  KEY `idx_marked_by` (`marked_by`),
  CONSTRAINT `fk_mark_detail` FOREIGN KEY (`task_detail_id`) REFERENCES `task_detail` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_mark_task` FOREIGN KEY (`task_id`) REFERENCES `task` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_mark_admin` FOREIGN KEY (`marked_by`) REFERENCES `admin_user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='任务明细标记表';
