package anticafe;
import java.nio.file.*;
import java.util.*;
public final class Main {
    public static void main(String[] args) throws Exception {
        if(args.length!=2) throw new IllegalArgumentException("Usage: Main <scenario-directory> <output-directory>");
        Scenario s=Scenario.load(Path.of(args[0]));
        for(SeatingStrategy strategy:List.of(new FirstFit(),new BestFit(),new WorstFit())){
            var result=new Simulator(strategy).run(s);
            CsvExporter.write(Path.of(args[1]),strategy.name(),result);
            long served=result.visits().stream().filter(v->v.status()==Visit.Status.PAID).count();
            System.out.printf("%s: served=%d/%d, revenue_kop=%d%n",strategy.name(),served,s.requests().size(),
                result.timeline().get(result.timeline().size()-1).revenueKop());
        }
    }
}
