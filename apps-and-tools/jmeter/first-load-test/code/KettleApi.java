import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

// Kettle Ridge demo API. Kettle Ridge is a made-up outdoor gear company; all data is made up.
// Listens on 127.0.0.1 only. Start: java KettleApi.java   Stop: Ctrl+C
public class KettleApi {
    static final Map<String, String> PRODUCTS = new LinkedHashMap<>();
    static final Map<String, String> ORDERS = new ConcurrentHashMap<>();
    static final AtomicInteger NEXT_ORDER = new AtomicInteger(60001);
    static final Pattern PRODUCT_ID = Pattern.compile("\"product_id\"\\s*:\\s*\"([A-Z0-9-]+)\"");

    static void product(String id, String name, String price) {
        PRODUCTS.put(id, "{\"id\":\"" + id + "\",\"name\":\"" + name + "\",\"price\":" + price + ",\"in_stock\":true}");
    }

    public static void main(String[] args) throws IOException {
        product("EMBER-2", "Ember 2 Stove", "129.00");
        product("LAKE-3", "Lakeshore 3 Tent", "389.00");
        product("PORT-45", "Portage 45 Pack", "219.00");
        product("NS-20F", "Northstar 20F Bag", "279.00");
        product("FUEL-230", "Fuel Canister 230 g", "7.50");
        product("MUG-SET", "Mug Set", "24.00");
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 8080), 200);
        // A small shop server: 4 workers, about 25 ms of work per request (like a database call).
        server.setExecutor(Executors.newFixedThreadPool(4));
        server.createContext("/products", KettleApi::products);
        server.createContext("/orders", KettleApi::orders);
        server.start();
        System.out.println("Kettle Ridge demo API (made-up data) on http://127.0.0.1:8080  Stop: Ctrl+C");
    }

    static void work() {
        try { Thread.sleep(25); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }

    static void products(HttpExchange ex) throws IOException {
        work();
        String path = ex.getRequestURI().getPath();
        if (!"GET".equals(ex.getRequestMethod())) { send(ex, 405, "{\"error\":\"use GET\"}"); return; }
        if (path.equals("/products") || path.equals("/products/")) {
            send(ex, 200, "[" + String.join(",", PRODUCTS.values()) + "]");
            return;
        }
        String body = path.startsWith("/products/") ? PRODUCTS.get(path.substring(10)) : null;
        if (body == null) send(ex, 404, "{\"error\":\"no such product\"}");
        else send(ex, 200, body);
    }

    static void orders(HttpExchange ex) throws IOException {
        work();
        String path = ex.getRequestURI().getPath();
        if ("GET".equals(ex.getRequestMethod()) && path.startsWith("/orders/")) {
            String order = ORDERS.get(path.substring(8));
            if (order == null) send(ex, 404, "{\"error\":\"no such order\"}");
            else send(ex, 200, order);
            return;
        }
        if (!"POST".equals(ex.getRequestMethod()) || !path.equals("/orders")) {
            send(ex, 405, "{\"error\":\"use POST /orders or GET /orders/{id}\"}");
            return;
        }
        String body = new String(ex.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
        Matcher m = PRODUCT_ID.matcher(body);
        if (!m.find() || !PRODUCTS.containsKey(m.group(1))) {
            send(ex, 400, "{\"error\":\"unknown product_id\"}");
            return;
        }
        String id = "W-" + NEXT_ORDER.getAndIncrement();
        String order = "{\"order_id\":\"" + id + "\",\"product_id\":\"" + m.group(1) + "\",\"status\":\"received\"}";
        ORDERS.put(id, order);
        send(ex, 201, order);
    }

    static void send(HttpExchange ex, int code, String json) throws IOException {
        byte[] bytes = json.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", "application/json");
        ex.sendResponseHeaders(code, bytes.length);
        try (OutputStream os = ex.getResponseBody()) { os.write(bytes); }
    }
}
