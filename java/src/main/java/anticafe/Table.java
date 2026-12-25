package anticafe;
public record Table(int id, int capacity) {
    public Table {
        if (id <= 0 || capacity <= 0) throw new IllegalArgumentException("Invalid table");
    }
}
