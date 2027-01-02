/* Salida de audio de Linux (ALSA; en los escritorios actuales pasa por PipeWire o PulseAudio). */
#include <alsa/asoundlib.h>
#include <stddef.h>
#include <stdint.h>

static snd_pcm_t *dev;

/* 0 = bien; si no, el codigo de error de ALSA. */
uint32_t beats_audio_open(uint32_t rate) {
    int r = snd_pcm_open(&dev, "default", SND_PCM_STREAM_PLAYBACK, 0);
    if (r >= 0) r = snd_pcm_set_params(dev, SND_PCM_FORMAT_S16_LE, SND_PCM_ACCESS_RW_INTERLEAVED, 2, rate, 1, 40000);
    if (r >= 0) return 0;
    if (dev) snd_pcm_close(dev);
    dev = NULL;
    return (uint32_t)-r;
}

/* Espera a que haya lugar. */
uint32_t beats_audio_write(const int16_t *data, size_t n) {
    if (!dev) return 1;
    n /= 2; /* cuadros estereo */
    while (n > 0) {
        snd_pcm_sframes_t w = snd_pcm_writei(dev, data, n);
        if (w < 0) w = snd_pcm_recover(dev, (int)w, 1);
        if (w < 0) return (uint32_t)-w;
        data += w * 2;
        n -= (size_t)w;
    }
    return 0;
}

void beats_audio_close(void) {
    if (!dev) return;
    snd_pcm_drop(dev);
    snd_pcm_close(dev);
    dev = NULL;
}
