package anticafe;
import java.util.List;
import java.util.Map;
public interface SeatingStrategy {
    Table select(List<Table> tables, Map<Integer, Integer> occupied, int size);
    String name();
}
