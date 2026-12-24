package demo;

import java.util.List;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;

@SpringBootApplication
@RestController
public class Shelf {
    private final JdbcTemplate db;

    public Shelf(JdbcTemplate db) {
        this.db = db;
        db.execute("CREATE TABLE IF NOT EXISTS books (id INT PRIMARY KEY, title VARCHAR(100) NOT NULL)");
    }

    public static void main(String[] args) {
        SpringApplication.run(Shelf.class, args);
    }

    @PutMapping("/books/{id}")
    public void save(@PathVariable("id") int id, @RequestParam("title") String title) {
        db.update("INSERT INTO books(id,title) VALUES (?,?) ON DUPLICATE KEY UPDATE title=?", id, title, title);
    }

    @GetMapping("/books/{id}")
    public List<String> read(@PathVariable("id") int id) {
        return db.queryForList("SELECT title FROM books WHERE id=?", String.class, id);
    }
}
