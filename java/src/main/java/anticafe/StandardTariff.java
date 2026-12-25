package anticafe;
public final class StandardTariff extends Tariff {
    @Override protected long perGuest(int minutes) { return 300L*minutes; }
}
