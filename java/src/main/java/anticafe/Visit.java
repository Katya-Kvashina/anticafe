package anticafe;
public final class Visit {
    public enum Status { REJECTED, ACTIVE, AWAITING_PAYMENT, PAID }
    private final Request request;
    private final Table table;
    private Status status;
    private Integer end;
    private long amount;
    public Visit(Request request, Table table) {
        this.request=request; this.table=table;
        if(table!=null && request.size()>table.capacity()) throw new IllegalArgumentException("Capacity");
        status=table==null?Status.REJECTED:Status.ACTIVE;
    }
    public Request request(){return request;}
    public Table table(){return table;}
    public Status status(){return status;}
    public Integer end(){return end;}
    public long amount(){return amount;}
    public void finish(int minute){
        if(status!=Status.ACTIVE || minute<request.arrival()) throw new IllegalArgumentException("Invalid end or state");
        amount=Tariff.of(request.tariff()).price(minute-request.arrival(),request.size());
        end=minute; status=Status.AWAITING_PAYMENT;
    }
    public long confirmPayment(boolean success){
        if(status!=Status.AWAITING_PAYMENT) throw new IllegalArgumentException("Invalid payment state");
        if(!success) return 0;
        status=Status.PAID; return amount;
    }
}
