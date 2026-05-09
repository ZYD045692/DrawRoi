import java.sql.*;
import java.util.logging.Logger;

public class CheckTask {
    private static final Logger log = Logger.getLogger(CheckTask.class.getName());

    public static void main(String[] args) throws Exception {
        String url = "jdbc:mysql://localhost:3306/drawroi?useUnicode=true&characterEncoding=UTF-8&serverTimezone=Asia/Shanghai&useSSL=false";
        try (Connection conn = DriverManager.getConnection(url, "root", "123456");
             Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery("SELECT id, name, status, processed_count, total_count FROM task WHERE id IN (37,38,39,40)")) {
            while (rs.next()) {
                log.info(rs.getLong("id") + " | " + rs.getString("name") + " | status=" + rs.getInt("status") + " | " + rs.getInt("processed_count") + "/" + rs.getInt("total_count"));
            }
        }
    }
}
