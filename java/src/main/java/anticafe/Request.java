package anticafe;
public record Request(int id, int arrival, int size, int duration, String tariff) {
    public Request {
        if(id<=0 || arrival<0 || size<=0 || duration<=0 ||
            (!"standard".equals(tariff) && !"capped".equals(tariff)))
            throw new IllegalArgumentException("Invalid request");
        Math.addExact(arrival, duration);
    }
}
