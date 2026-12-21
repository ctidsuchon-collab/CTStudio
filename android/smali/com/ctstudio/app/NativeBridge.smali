.class public Lcom/ctstudio/app/NativeBridge;
.super Ljava/lang/Object;
.source "NativeBridge.java"


# instance fields
.field private act:Lcom/ctstudio/app/MainActivity;

.field private good:Ljava/util/ArrayList;

.field private tts:Landroid/speech/tts/TextToSpeech;


# direct methods
.method public constructor <init>(Landroid/content/Context;)V
    .locals 2

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    new-instance v0, Landroid/speech/tts/TextToSpeech;

    const/4 v1, 0x0

    invoke-direct {v0, p1, v1}, Landroid/speech/tts/TextToSpeech;-><init>(Landroid/content/Context;Landroid/speech/tts/TextToSpeech$OnInitListener;)V

    iput-object v0, p0, Lcom/ctstudio/app/NativeBridge;->tts:Landroid/speech/tts/TextToSpeech;

    check-cast p1, Lcom/ctstudio/app/MainActivity;

    iput-object p1, p0, Lcom/ctstudio/app/NativeBridge;->act:Lcom/ctstudio/app/MainActivity;

    return-void
.end method

.method private loadVoices()V
    .locals 8

    iget-object v0, p0, Lcom/ctstudio/app/NativeBridge;->good:Ljava/util/ArrayList;

    if-nez v0, :cond_3

    iget-object v1, p0, Lcom/ctstudio/app/NativeBridge;->tts:Landroid/speech/tts/TextToSpeech;

    if-eqz v1, :cond_3

    :try_start_0
    invoke-virtual {v1}, Landroid/speech/tts/TextToSpeech;->getVoices()Ljava/util/Set;

    move-result-object v2

    if-eqz v2, :cond_3

    new-instance v0, Ljava/util/ArrayList;

    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V

    invoke-interface {v2}, Ljava/util/Set;->iterator()Ljava/util/Iterator;

    move-result-object v3

    :cond_0
    :goto_0
    invoke-interface {v3}, Ljava/util/Iterator;->hasNext()Z

    move-result v4

    if-eqz v4, :cond_2

    invoke-interface {v3}, Ljava/util/Iterator;->next()Ljava/lang/Object;

    move-result-object v4

    check-cast v4, Landroid/speech/tts/Voice;

    invoke-virtual {v4}, Landroid/speech/tts/Voice;->getLocale()Ljava/util/Locale;

    move-result-object v5

    invoke-virtual {v5}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;

    move-result-object v5

    const-string v6, "en"

    invoke-virtual {v6, v5}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v5

    if-eqz v5, :cond_0

    invoke-virtual {v4}, Landroid/speech/tts/Voice;->isNetworkConnectionRequired()Z

    move-result v5

    if-nez v5, :cond_0

    invoke-virtual {v4}, Landroid/speech/tts/Voice;->getFeatures()Ljava/util/Set;

    move-result-object v5

    if-eqz v5, :cond_1

    const-string v6, "notInstalled"

    invoke-interface {v5, v6}, Ljava/util/Set;->contains(Ljava/lang/Object;)Z

    move-result v5

    if-nez v5, :cond_0

    :cond_1
    invoke-virtual {v4}, Landroid/speech/tts/Voice;->getQuality()I

    move-result v5

    const/16 v6, 0x12c

    if-lt v5, v6, :cond_0

    invoke-virtual {v0, v4}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    goto :goto_0

    :cond_2
    invoke-virtual {v0}, Ljava/util/ArrayList;->size()I

    move-result v4

    if-eqz v4, :cond_3

    iput-object v0, p0, Lcom/ctstudio/app/NativeBridge;->good:Ljava/util/ArrayList;
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_0

    :catch_0
    :cond_3
    return-void
.end method


# virtual methods
.method public immersive(Z)V
    .locals 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    iget-object v0, p0, Lcom/ctstudio/app/NativeBridge;->act:Lcom/ctstudio/app/MainActivity;

    if-eqz v0, :cond_0

    iput-boolean p1, v0, Lcom/ctstudio/app/MainActivity;->game:Z

    new-instance v1, Lcom/ctstudio/app/ImmRun;

    invoke-direct {v1, v0}, Lcom/ctstudio/app/ImmRun;-><init>(Lcom/ctstudio/app/MainActivity;)V

    invoke-virtual {v0, v1}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V

    :cond_0
    return-void
.end method

.method public speak(Ljava/lang/String;FFI)V
    .locals 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    iget-object v0, p0, Lcom/ctstudio/app/NativeBridge;->tts:Landroid/speech/tts/TextToSpeech;

    if-eqz v0, :cond_0

    sget-object v1, Ljava/util/Locale;->US:Ljava/util/Locale;

    invoke-virtual {v0, v1}, Landroid/speech/tts/TextToSpeech;->setLanguage(Ljava/util/Locale;)I

    invoke-virtual {v0, p2}, Landroid/speech/tts/TextToSpeech;->setSpeechRate(F)I

    invoke-virtual {v0, p3}, Landroid/speech/tts/TextToSpeech;->setPitch(F)I

    rsub-int/lit8 v1, p4, 0x1

    const/4 v2, 0x0

    const-string v3, "ct"

    invoke-virtual {v0, p1, v1, v2, v3}, Landroid/speech/tts/TextToSpeech;->speak(Ljava/lang/CharSequence;ILandroid/os/Bundle;Ljava/lang/String;)I

    :cond_0
    return-void
.end method

.method public speakL(Ljava/lang/String;Ljava/lang/String;FI)V
    .locals 5
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    iget-object v0, p0, Lcom/ctstudio/app/NativeBridge;->tts:Landroid/speech/tts/TextToSpeech;

    if-eqz v0, :cond_0

    invoke-static {p2}, Ljava/util/Locale;->forLanguageTag(Ljava/lang/String;)Ljava/util/Locale;

    move-result-object v1

    invoke-virtual {v0, v1}, Landroid/speech/tts/TextToSpeech;->setLanguage(Ljava/util/Locale;)I

    invoke-virtual {v0, p3}, Landroid/speech/tts/TextToSpeech;->setSpeechRate(F)I

    const/high16 v1, 0x3f800000    # 1.0f

    invoke-virtual {v0, v1}, Landroid/speech/tts/TextToSpeech;->setPitch(F)I

    rsub-int/lit8 v1, p4, 0x1

    const/4 v2, 0x0

    const-string v3, "ctl"

    invoke-virtual {v0, p1, v1, v2, v3}, Landroid/speech/tts/TextToSpeech;->speak(Ljava/lang/CharSequence;ILandroid/os/Bundle;Ljava/lang/String;)I

    :cond_0
    return-void
.end method

.method public speakV(Ljava/lang/String;FFII)V
    .locals 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    invoke-direct {p0}, Lcom/ctstudio/app/NativeBridge;->loadVoices()V

    iget-object v0, p0, Lcom/ctstudio/app/NativeBridge;->tts:Landroid/speech/tts/TextToSpeech;

    if-eqz v0, :cond_1

    iget-object v1, p0, Lcom/ctstudio/app/NativeBridge;->good:Ljava/util/ArrayList;

    if-eqz v1, :cond_0

    invoke-virtual {v1}, Ljava/util/ArrayList;->size()I

    move-result v2

    if-eqz v2, :cond_0

    rem-int v3, p5, v2

    invoke-virtual {v1, v3}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;

    move-result-object v3

    check-cast v3, Landroid/speech/tts/Voice;

    invoke-virtual {v0, v3}, Landroid/speech/tts/TextToSpeech;->setVoice(Landroid/speech/tts/Voice;)I

    goto :goto_0

    :cond_0
    sget-object v1, Ljava/util/Locale;->US:Ljava/util/Locale;

    invoke-virtual {v0, v1}, Landroid/speech/tts/TextToSpeech;->setLanguage(Ljava/util/Locale;)I

    :goto_0
    invoke-virtual {v0, p2}, Landroid/speech/tts/TextToSpeech;->setSpeechRate(F)I

    invoke-virtual {v0, p3}, Landroid/speech/tts/TextToSpeech;->setPitch(F)I

    rsub-int/lit8 v1, p4, 0x1

    const/4 v2, 0x0

    const-string v3, "ct"

    invoke-virtual {v0, p1, v1, v2, v3}, Landroid/speech/tts/TextToSpeech;->speak(Ljava/lang/CharSequence;ILandroid/os/Bundle;Ljava/lang/String;)I

    :cond_1
    return-void
.end method

.method public stop()V
    .locals 1
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    iget-object v0, p0, Lcom/ctstudio/app/NativeBridge;->tts:Landroid/speech/tts/TextToSpeech;

    if-eqz v0, :cond_0

    invoke-virtual {v0}, Landroid/speech/tts/TextToSpeech;->stop()I

    :cond_0
    return-void
.end method
