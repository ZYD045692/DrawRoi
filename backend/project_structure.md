# Project Structure

```text
├── .idea/                  # idea配置文件
├── .mvn/                   # maven相关配置
├── db/                     # 存放SQL初始化脚本
├── src/                    # 项目源代码和资源文件的根目录
│   ├── main/               # src/main/ 主代码与资源
│   │   ├── java/           # Java 源代码
│   │   │   └── com/
│   │   │       ├── annotation/    # 存放自定义的注解
│   │   │       ├── config/        # 存放Spring的各种配置类
│   │   │       ├── controller/    # 存放控制器（Controller）类
│   │   │       ├── dao/           # 数据访问对象接口，负责与数据库直接交互
│   │   │       ├── entity/        # 存放实体类，通常与数据库表结构一一对应
│   │   │       ├── handler/       # 存放处理器
│   │   │       ├── interceptor/   # 存放拦截器，如日志、权限校验
│   │   │       ├── service/       # 存放业务逻辑层
│   │   │       ├── utils/         # 工具类
│   │   │       └── ws/            # 存放WebSocket相关的配置
│   │   ├── SpringbootSchemaApplication.java  # 主启动类，是应用的入口
│   │   └── resources/      # 资源文件
│   │       ├── mapper/            # 存放MyBatis框架的SQL映射文件（*.xml）
│   │       ├── static.upload/    # 存放静态资源文件
│   │       └── application.yml   # Spring Boot的核心配置文件
│   └── test/               # 存放所有单元测试和集成测试的Java类
├── pom.xml                 # Maven项目的核心配置文件，用于管理项目依赖
```
mvnw spring-boot:run
# 或
java -jar target/drawroi-0.0.1-SNAPSHOT.jar

http://localhost:8080/swagger-ui.html