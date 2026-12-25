package anticafe;
import java.nio.file.*;
import java.io.*;
import java.util.*;
public final class CsvExporter {
    private CsvExporter(){}
    public static void write(Path output,String name,Simulator.Result result)throws IOException{
        Files.createDirectories(output);
        StringBuilder v=new StringBuilder("id,arrival,size,duration,tariff,status,table_id,start,end,amount_kop\n");
        for(Visit visit:result.visits()){
            Request r=visit.request(); Table t=visit.table();
            v.append(String.join(",",String.valueOf(r.id()),String.valueOf(r.arrival()),String.valueOf(r.size()),
                String.valueOf(r.duration()),r.tariff(),visit.status().name().toLowerCase(Locale.ROOT),
                t==null?"":String.valueOf(t.id()),t==null?"":String.valueOf(r.arrival()),
                visit.end()==null?"":String.valueOf(visit.end()),String.valueOf(visit.amount()))).append('\n');
        }
        Files.writeString(output.resolve(name+"_visits.csv"),v);
        StringBuilder s=new StringBuilder("minute,occupied_tables,reserved_seats,occupied_seats,revenue_kop\n");
        for(var e:result.timeline()) s.append(e.minute()).append(',').append(e.occupiedTables()).append(',')
            .append(e.reservedSeats()).append(',').append(e.occupiedSeats()).append(',').append(e.revenueKop()).append('\n');
        Files.writeString(output.resolve(name+"_timeline.csv"),s);
    }
}
