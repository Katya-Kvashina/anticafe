package anticafe;
import java.util.*;
public final class FirstFit implements SeatingStrategy {
    public String name(){return "first";}
    public Table select(List<Table> tables, Map<Integer,Integer> occupied, int size){
        if(size<=0) throw new IllegalArgumentException("Invalid size");
        for(Table t:tables) if(t.capacity()>=size && !occupied.containsKey(t.id())) return t;
        return null;
    }
}
