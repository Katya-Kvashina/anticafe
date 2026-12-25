package anticafe;
import java.util.*;
import java.nio.file.*;
public final class SimulationTest {
    private static int passed=0;
    private static void check(boolean b){if(!b)throw new AssertionError();}
    private static void eq(long a,long b){check(a==b);}
    private static void invalid(Runnable task){try{task.run();}catch(IllegalArgumentException e){return;}throw new AssertionError("Expected rejected input");}
    private static void test(String name,Runnable task){task.run();passed++;System.out.println("PASS "+name);}
    private static Request r(int id,int time,int size){return new Request(id,time,size,10,"standard");}
    public static void main(String[] args) throws Exception {
        List<Table> t=List.of(new Table(1,4),new Table(2,2),new Table(3,6),new Table(4,2));
        test("strategies",()->{eq(new FirstFit().select(t,Map.of(),2).id(),1);eq(new BestFit().select(t,Map.of(),2).id(),2);eq(new WorstFit().select(t,Map.of(),2).id(),3);eq(new BestFit().select(t,Map.of(2,1),2).id(),4);});
        test("no_table",()->{check(new FirstFit().select(List.of(new Table(1,2)),Map.of(),3)==null);check(new BestFit().select(List.of(new Table(1,2)),Map.of(1,3),2)==null);});
        test("standard",()->{eq(Tariff.of("standard").price(60,2),36000);eq(Tariff.of("standard").price(0,1),0);});
        test("cap",()->{eq(Tariff.of("capped").price(149,2),119200);eq(Tariff.of("capped").price(150,2),120000);eq(Tariff.of("capped").price(200,2),120000);});
        test("invalid_price",()->{invalid(()->Tariff.of("standard").price(-1,2));invalid(()->Tariff.of("standard").price(1,0));invalid(()->Tariff.of("bad"));});
        test("payment_retry",()->{Visit v=new Visit(r(1,0,2),t.get(0));v.finish(10);eq(v.confirmPayment(false),0);check(v.status()==Visit.Status.AWAITING_PAYMENT);eq(v.confirmPayment(true),6000);check(v.status()==Visit.Status.PAID);invalid(()->v.confirmPayment(true));});
        test("bad_end",()->{Visit v=new Visit(r(1,5,2),t.get(0));invalid(()->v.finish(4));});
        test("departure_priority",()->{var s=new Simulator(new FirstFit()).run(new Scenario(List.of(new Table(1,2)),List.of(r(1,0,2),r(2,10,2))));check(s.visits().stream().allMatch(v->v.status()==Visit.Status.PAID));eq(s.timeline().getLast().revenueKop(),12000);eq(s.timeline().getLast().occupiedSeats(),0);});
        test("reject_overlap",()->{var s=new Simulator(new BestFit()).run(new Scenario(List.of(new Table(1,2)),List.of(r(1,0,2),r(2,5,2),r(3,6,4))));check(s.visits().get(1).status()==Visit.Status.REJECTED && s.visits().get(2).status()==Visit.Status.REJECTED);eq(s.timeline().getLast().revenueKop(),6000);});
        test("tie_break",()->eq(new WorstFit().select(List.of(new Table(1,4),new Table(2,4)),Map.of(),3).id(),1));
        test("empty_scenario",()->{var s=new Simulator(new BestFit()).run(new Scenario(t,List.of()));check(s.visits().isEmpty());eq(s.timeline().size(),1);});
        test("validation",()->invalid(()->new Request(1,0,2,0,"standard")));
        System.out.printf("%d tests passed%n",passed);
    }
}
