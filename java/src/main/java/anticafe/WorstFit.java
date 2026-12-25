package anticafe;
import java.util.*;
public final class WorstFit implements SeatingStrategy {
    public String name(){return "worst";}
    public Table select(List<Table> tables, Map<Integer,Integer> occupied, int size){
        if(size<=0) throw new IllegalArgumentException("Invalid size");
        Table chosen=null;
        for(Table t:tables) if(t.capacity()>=size && !occupied.containsKey(t.id()) &&
            (chosen==null || t.capacity()>chosen.capacity())) chosen=t;
        return chosen;
    }
}
