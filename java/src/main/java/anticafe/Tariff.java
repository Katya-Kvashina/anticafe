package anticafe;
public abstract class Tariff {
    public final long price(int minutes, int size) {
        if(minutes<0 || size<=0) throw new IllegalArgumentException("Invalid visit");
        return Math.multiplyExact(perGuest(minutes), size);
    }
    protected abstract long perGuest(int minutes);
    public static Tariff of(String name) {
        return switch(name) {
            case "standard" -> new StandardTariff();
            case "capped" -> new CappedTariff();
            default -> throw new IllegalArgumentException("Unknown tariff");
        };
    }
}
