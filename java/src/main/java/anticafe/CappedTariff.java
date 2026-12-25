package anticafe;
public final class CappedTariff extends Tariff {
    @Override protected long perGuest(int minutes) { return Math.min(400L*minutes, 60000L); }
}
