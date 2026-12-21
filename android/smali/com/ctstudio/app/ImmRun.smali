.class public Lcom/ctstudio/app/ImmRun;
.super Ljava/lang/Object;
.source "ImmRun.java"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public a:Lcom/ctstudio/app/MainActivity;


# direct methods
.method public constructor <init>(Lcom/ctstudio/app/MainActivity;)V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/ctstudio/app/ImmRun;->a:Lcom/ctstudio/app/MainActivity;

    return-void
.end method


# virtual methods
.method public run()V
    .locals 1

    iget-object v0, p0, Lcom/ctstudio/app/ImmRun;->a:Lcom/ctstudio/app/MainActivity;

    invoke-virtual {v0}, Lcom/ctstudio/app/MainActivity;->applyImmersive()V

    return-void
.end method
