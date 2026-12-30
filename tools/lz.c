/* Langrisser I&II bitstream LZ. Build: gcc -O2 -shared -static -o tools/lz.dll tools/lz.c */
#include <stdlib.h>
#include <string.h>
#define X __declspec(dllexport)
typedef unsigned char u8;
/* returns output length, or -1 on malformed data; *used = bytes consumed */
X int lz_dec(const u8 *b, int n, u8 *o, int cap, int *used) {
    long long p = 0, end = (long long)n * 8; int l = 0;
#define NEED(k) if (p + (k) > end) return -1
#define BIT() (b[p >> 3] >> (7 - (p & 7)) & 1)
    for (;;) {
        int v = 0, i, len = 0, d = 0, k = 0;
        NEED(24 > end - p ? 1 : 1);
#define GET(dst, c) do { NEED(c); dst = 0; for (i = 0; i < (c); i++, p++) dst = dst << 1 | BIT(); } while (0)
        GET(v, 1);
        if (v) {
            GET(v, 1);
            if (v) GET(v, 8);
            else { GET(v, 1); if (!v) GET(v, 4); else { static const u8 f[4] = {0x10, 0x30, 0x80, 0xff}; GET(v, 2); v = f[v]; } }
            if (l >= cap) return -1; o[l++] = v; continue;
        }
        while (k < 7) { GET(v, 1); if (!v) break; k++; }
        if (k == 7) { *used = (int)((p + 7) >> 3); return l; }
        if (k < 3) { len = k + 1; GET(d, 4); if (!d) d = 16; }
        else { if (k < 6) len = k - 1; else { GET(len, 4); len += 5; } GET(d, 8); if (!d) d = 256; }
        if (d > l || l + len > cap) return -1;
        while (len--) { o[l] = o[l - d]; l++; }
    }
}
/* optimal parse; returns compressed length (out needs n*10/8+16 bytes) */
X int lz_enc(const u8 *d, int n, u8 *out) {
    int *cost = malloc((n + 1) * sizeof(int)); short (*a)[2] = malloc((n + 1) * sizeof *a); int i, l, p = 0;
    cost[n] = 0;
    for (i = n - 1; i >= 0; i--) {
        int c = d[i], fix = c == 0x10 || c == 0x30 || c == 0x80 || c == 0xff, q, nl = 0, nd = 0, fl = 0, fd = 0;
        cost[i] = (fix ? 5 : c < 16 ? 7 : 10) + cost[i + 1]; a[i][0] = 0; a[i][1] = 0;
        for (q = 1; q <= 256 && q <= i; q++) {
            int m = 0; while (m < 20 && i + m < n && d[i + m - q] == d[i + m]) m++;
            if (q <= 16 && m > nl) nl = m, nd = q;
            if (m > fl) fl = m, fd = q;
        }
        for (l = 1; l <= nl && l <= 3; l++) if (5 + l + cost[i + l] < cost[i]) cost[i] = 5 + l + cost[i + l], a[i][0] = l, a[i][1] = nd;
        for (l = 2; l <= fl; l++) { int v = (l < 5 ? 11 + l : 20) + cost[i + l]; if (v < cost[i]) cost[i] = v, a[i][0] = l + 100, a[i][1] = fd; }
    }
    memset(out, 0, (cost[0] + 8 + 7) / 8 + 1);
#define PUT(v, c) do { int j; for (j = (c) - 1; j >= 0; j--, p++) if ((v) >> j & 1) out[p >> 3] |= 128 >> (p & 7); } while (0)
    for (i = 0; i < n;) {
        int k = a[i][0], q = a[i][1], c = d[i];
        if (!k) {
            if (c == 0x10) PUT(20, 5); else if (c == 0x30) PUT(21, 5); else if (c == 0x80) PUT(22, 5); else if (c == 0xff) PUT(23, 5);
            else if (c < 16) { PUT(4, 3); PUT(c, 4); } else { PUT(3, 2); PUT(c, 8); }
            i++;
        } else if (k < 100) { if (k == 1) PUT(0, 2); else if (k == 2) PUT(2, 3); else PUT(6, 4); PUT(q & 15, 4); i += k; }
        else { l = k - 100; if (l == 2) PUT(14, 5); else if (l == 3) PUT(30, 6); else if (l == 4) PUT(62, 7); else { PUT(126, 8); PUT(l - 5, 4); } PUT(q & 255, 8); i += l; }
    }
    PUT(127, 8); free(cost); free(a); return (p + 7) >> 3;
}

/* Mode 2 Form 1 EDC/ECC over n raw 2352-byte sectors, in place */
static u8 ef[256], eb[256]; static unsigned et[256]; static int ready;
static void ecc(const u8 *s, int maj, int min, int mm, int mi, u8 *o) {
    int sz = maj * min, a, b; for (a = 0; a < maj; a++) { int ix = (a >> 1) * mm + (a & 1); u8 x = 0, y = 0;
        for (b = 0; b < min; b++) { u8 t = s[ix]; ix += mi; if (ix >= sz) ix -= sz; x ^= t; y ^= t; x = ef[x]; }
        x = eb[ef[x] ^ y]; o[a] = x; o[a + maj] = x ^ y; } }
X void cd_fix(u8 *s, int n) {
    int i, j; if (!ready) { for (i = 0; i < 256; i++) { unsigned e = i; j = i << 1 ^ (i & 128 ? 0x11d : 0); ef[i] = j; eb[(i ^ j) & 255] = i; for (j = 0; j < 8; j++) e = e >> 1 ^ (e & 1 ? 0xD8018001u : 0); et[i] = e; } ready = 1; }
    for (; n--; s += 2352) { unsigned e = 0; u8 h[4]; for (i = 16; i < 2072; i++) e = e >> 8 ^ et[(e ^ s[i]) & 255];
        for (i = 0; i < 4; i++) s[2072 + i] = e >> (8 * i); memcpy(h, s + 12, 4); memset(s + 12, 0, 4);
        ecc(s + 12, 86, 24, 2, 86, s + 2076); ecc(s + 12, 52, 43, 86, 88, s + 2248); memcpy(s + 12, h, 4); } }
