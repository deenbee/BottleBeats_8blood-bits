/* Salida de audio de Windows (waveOut): lo unico de Bottle Beats que no esta en Blood. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <mmsystem.h>
#include <stdint.h>
#include <string.h>

#define BLOCKS 4
#define MAX_BLOCK 4096

static HWAVEOUT dev;
static HANDLE done;
static WAVEHDR hdr[BLOCKS];
static int16_t pcm[BLOCKS][MAX_BLOCK];
static int next;

/* 0 = bien; si no, el codigo de error de Windows. */
uint32_t beats_audio_open(uint32_t rate) {
    WAVEFORMATEX f = {WAVE_FORMAT_PCM, 2, rate, rate * 4, 4, 16, 0};
    done = CreateEventW(NULL, FALSE, FALSE, NULL);
    if (!done) return GetLastError();
    MMRESULT r = waveOutOpen(&dev, WAVE_MAPPER, &f, (DWORD_PTR)done, 0, CALLBACK_EVENT);
    if (r) { CloseHandle(done); done = NULL; dev = NULL; }
    return r;
}

/* Encola un bloque; si los cuatro estan ocupados, espera a que termine uno. */
uint32_t beats_audio_write(const int16_t *data, size_t n) {
    WAVEHDR *h = &hdr[next];
    if (!dev || n > MAX_BLOCK) return 1;
    while (h->dwFlags & WHDR_INQUEUE)
        if (WaitForSingleObject(done, 1000) != WAIT_OBJECT_0) return 2;
    if (h->dwFlags & WHDR_PREPARED) waveOutUnprepareHeader(dev, h, sizeof *h);
    memcpy(pcm[next], data, n * 2);
    memset(h, 0, sizeof *h);
    h->lpData = (LPSTR)pcm[next];
    h->dwBufferLength = (DWORD)(n * 2);
    MMRESULT r = waveOutPrepareHeader(dev, h, sizeof *h);
    if (!r) r = waveOutWrite(dev, h, sizeof *h);
    next = (next + 1) % BLOCKS;
    return r;
}

void beats_audio_close(void) {
    if (!dev) return;
    waveOutReset(dev);
    for (int i = 0; i < BLOCKS; i++)
        if (hdr[i].dwFlags & WHDR_PREPARED) waveOutUnprepareHeader(dev, &hdr[i], sizeof hdr[i]);
    waveOutClose(dev);
    CloseHandle(done);
    dev = NULL;
}
