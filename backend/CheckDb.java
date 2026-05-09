import java.sql.*;
import java.util.logging.Logger;

public class CheckDb {
    private static final Logger log = Logger.getLogger(CheckDb.class.getName());

    public static void main(String[] args) throws Exception {
        String url = "jdbc:mysql://localhost:3306/drawroi?useUnicode=true&characterEncoding=UTF-8&serverTimezone=Asia/Shanghai&useSSL=false";
        try (Connection conn = DriverManager.getConnection(url, "root", "123456");
             Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery(
                 "SELECT id, task_id, name, opt_image_url, result_url, status FROM task_detail WHERE task_id IN (37,38,39,40) ORDER BY task_id, id")) {
            while (rs.next()) {
                log.info(rs.getLong("id") + " | " + rs.getLong("task_id") + " | " + rs.getString("name") + " | " + rs.getString("opt_image_url") + " | " + rs.getString("result_url") + " | " + rs.getInt("status"));
            }
        }
    }
}
