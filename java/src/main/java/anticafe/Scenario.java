package anticafe;
import java.nio.file.*;
import java.io.*;
import java.util.*;
public record Scenario(List<Table> tables, List<Request> requests) {
    public static Scenario load(Path dir) throws IOException {
        List<Table> tables=new ArrayList<>(); List<Request> requests=new ArrayList<>();
        Set<Integer> ids=new HashSet<>();
        List<String> lines=Files.readAllLines(dir.resolve("tables.csv"));
        if(lines.isEmpty() || !lines.get(0).equals("id,capacity")) throw new IllegalArgumentException("Table header");
        for(String line:lines.subList(1,lines.size())){
            String[] p=line.split(",",-1); if(p.length!=2) throw new IllegalArgumentException("Table format");
            Table t=new Table(Integer.parseInt(p[0]),Integer.parseInt(p[1]));
            if(!ids.add(t.id())) throw new IllegalArgumentException("Duplicate table");
            tables.add(t);
        }
        if(tables.isEmpty()) throw new IllegalArgumentException("No tables");
        ids.clear();
        lines=Files.readAllLines(dir.resolve("requests.csv"));
        if(lines.isEmpty() || !lines.get(0).equals("id,arrival,size,duration,tariff")) throw new IllegalArgumentException("Request header");
        for(String line:lines.subList(1,lines.size())){
            String[] p=line.split(",",-1); if(p.length!=5) throw new IllegalArgumentException("Request format");
            Request r=new Request(Integer.parseInt(p[0]),Integer.parseInt(p[1]),Integer.parseInt(p[2]),Integer.parseInt(p[3]),p[4]);
            if(!ids.add(r.id())) throw new IllegalArgumentException("Duplicate request");
            requests.add(r);
        }
        tables.sort(Comparator.comparingInt(Table::id));
        requests.sort(Comparator.comparingInt(Request::arrival).thenComparingInt(Request::id));
        return new Scenario(List.copyOf(tables),List.copyOf(requests));
    }
}
