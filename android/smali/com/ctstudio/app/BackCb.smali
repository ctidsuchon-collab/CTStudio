.class public Lcom/ctstudio/app/BackCb;
.super Ljava/lang/Object;
.source "BackCb.java"

# interfaces
.implements Landroid/webkit/ValueCallback;


# instance fields
.field public a:Lcom/ctstudio/app/MainActivity;


# direct methods
.method public constructor <init>(Lcom/ctstudio/app/MainActivity;)V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/ctstudio/app/BackCb;->a:Lcom/ctstudio/app/MainActivity;

    return-void
.end method


# virtual methods
.method public onReceiveValue(Ljava/lang/Object;)V
    .locals 2

    const-string v0, "\"1\""

    invoke-virtual {v0, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-nez v0, :cond_0

    iget-object v1, p0, Lcom/ctstudio/app/BackCb;->a:Lcom/ctstudio/app/MainActivity;

    invoke-virtual {v1}, Lcom/ctstudio/app/MainActivity;->finish()V

    :cond_0
    return-void
.end method
