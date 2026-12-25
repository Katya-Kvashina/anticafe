package anticafe;
import java.util.*;
public final class Simulator {
    public record Event(int minute,int visitId){}
    public record Snapshot(int minute,int occupiedTables,int reservedSeats,int occupiedSeats,long revenueKop){}
    public record Result(List<Visit> visits,List<Snapshot> timeline){}
    private final SeatingStrategy strategy;
    public Simulator(SeatingStrategy strategy){this.strategy=strategy;}
    public Result run(Scenario scenario){
        List<Table> tables=scenario.tables().stream().sorted(Comparator.comparingInt(Table::id)).toList();
        List<Request> requests=scenario.requests().stream().sorted(Comparator.comparingInt(Request::arrival).thenComparingInt(Request::id)).toList();
        Map<Integer,Integer> occupied=new HashMap<>();
        Map<Integer,Visit> visits=new HashMap<>();
        PriorityQueue<Event> queue=new PriorityQueue<>(Comparator.comparingInt(Event::minute).thenComparingInt(Event::visitId));
        List<Snapshot> timeline=new ArrayList<>();
        long revenue=0;
        record(timeline,0,tables,occupied,visits,revenue);
        for(Request r:requests){
            while(!queue.isEmpty() && queue.peek().minute()<=r.arrival()){
                Event e=queue.remove(); revenue+=depart(e,occupied,visits);
                record(timeline,e.minute(),tables,occupied,visits,revenue);
            }
            if(visits.containsKey(r.id())) throw new IllegalArgumentException("Duplicate request");
            Table t=strategy.select(tables,occupied,r.size());
            Visit v=new Visit(r,t); visits.put(r.id(),v);
            if(t!=null){
                occupied.put(t.id(),r.id());
                queue.add(new Event(Math.addExact(r.arrival(),r.duration()),r.id()));
            }
            record(timeline,r.arrival(),tables,occupied,visits,revenue);
        }
        while(!queue.isEmpty()){
            Event e=queue.remove(); revenue+=depart(e,occupied,visits);
            record(timeline,e.minute(),tables,occupied,visits,revenue);
        }
        return new Result(visits.values().stream().sorted(Comparator.comparingInt(v -> v.request().id())).toList(),List.copyOf(timeline));
    }
    private long depart(Event event,Map<Integer,Integer> occupied,Map<Integer,Visit> visits){
        Visit v=visits.get(event.visitId());
        v.finish(event.minute()); long amount=v.confirmPayment(true);
        occupied.remove(v.table().id());
        return amount;
    }
    private void record(List<Snapshot> timeline,int minute,List<Table> tables,Map<Integer,Integer> occupied,Map<Integer,Visit> visits,long revenue){
        int reserved=0, guests=0;
        for(Table t:tables) if(occupied.containsKey(t.id())){
            reserved+=t.capacity(); guests+=visits.get(occupied.get(t.id())).request().size();
        }
        Snapshot s=new Snapshot(minute,occupied.size(),reserved,guests,revenue);
        if(!timeline.isEmpty() && timeline.get(timeline.size()-1).minute()==minute) timeline.set(timeline.size()-1,s);
        else timeline.add(s);
    }
}
