/* PlayStation STR video, bitstream version 2: codes <-> bits, nothing is dequantised here.
   Build: gcc -O2 -shared -static -o tools/strv2.dll tools/strv2.c */
#include <string.h>
#define X __declspec(dllexport)
typedef unsigned char u8; typedef unsigned short u16; typedef short s16;
static const struct { const char *c; u8 r, l; } T[] = {
{"11",0,1},{"011",1,1},{"0100",0,2},{"0101",2,1},{"00101",0,3},{"00110",4,1},{"00111",3,1},{"000100",7,1},{"000101",6,1},{"000110",1,2},{"000111",5,1},
{"0000100",2,2},{"0000101",9,1},{"0000110",0,4},{"0000111",8,1},{"00100000",13,1},{"00100001",0,6},{"00100010",12,1},{"00100011",11,1},{"00100100",3,2},
{"00100101",1,3},{"00100110",0,5},{"00100111",10,1},{"0000001000",16,1},{"0000001001",5,2},{"0000001010",0,7},{"0000001011",2,3},{"0000001100",1,4},
{"0000001101",15,1},{"0000001110",14,1},{"0000001111",4,2},{"000000010000",0,11},{"000000010001",8,2},{"000000010010",4,3},{"000000010011",0,10},
{"000000010100",2,4},{"000000010101",7,2},{"000000010110",21,1},{"000000010111",20,1},{"000000011000",0,9},{"000000011001",19,1},{"000000011010",18,1},
{"000000011011",1,5},{"000000011100",3,3},{"000000011101",0,8},{"000000011110",6,2},{"000000011111",17,1},{"0000000010000",10,2},{"0000000010001",9,2},
{"0000000010010",5,3},{"0000000010011",3,4},{"0000000010100",2,5},{"0000000010101",1,7},{"0000000010110",1,6},{"0000000010111",0,15},{"0000000011000",0,14},
{"0000000011001",0,13},{"0000000011010",0,12},{"0000000011011",26,1},{"0000000011100",25,1},{"0000000011101",24,1},{"0000000011110",23,1},{"0000000011111",22,1},
{"00000000010000",0,31},{"00000000010001",0,30},{"00000000010010",0,29},{"00000000010011",0,28},{"00000000010100",0,27},{"00000000010101",0,26},{"00000000010110",0,25},
{"00000000010111",0,24},{"00000000011000",0,23},{"00000000011001",0,22},{"00000000011010",0,21},{"00000000011011",0,20},{"00000000011100",0,19},{"00000000011101",0,18},
{"00000000011110",0,17},{"00000000011111",0,16},{"000000000010000",0,40},{"000000000010001",0,39},{"000000000010010",0,38},{"000000000010011",0,37},
{"000000000010100",0,36},{"000000000010101",0,35},{"000000000010110",0,34},{"000000000010111",0,33},{"000000000011000",0,32},{"000000000011001",1,14},
{"000000000011010",1,13},{"000000000011011",1,12},{"000000000011100",1,11},{"000000000011101",1,10},{"000000000011110",1,9},{"000000000011111",1,8},
{"0000000000010000",1,18},{"0000000000010001",1,17},{"0000000000010010",1,16},{"0000000000010011",1,15},{"0000000000010100",6,3},{"0000000000010101",16,2},
{"0000000000010110",15,2},{"0000000000010111",14,2},{"0000000000011000",13,2},{"0000000000011001",12,2},{"0000000000011010",11,2},{"0000000000011011",31,1},
{"0000000000011100",30,1},{"0000000000011101",29,1},{"0000000000011110",28,1},{"0000000000011111",27,1}};
#define NT ((int)(sizeof T / sizeof *T))
static u8 dl[65536], di[65536], el[64][64]; static u16 ec[64][64]; static int ready;
static void init(void) {
    int i, j; if (ready) return; memset(dl, 0, sizeof dl); memset(el, 0, sizeof el);
    for (i = 0; i < NT; i++) { int n = (int)strlen(T[i].c), v = 0; for (j = 0; j < n; j++) v = v << 1 | (T[i].c[j] - '0');
        el[T[i].r][T[i].l] = n; ec[T[i].r][T[i].l] = v; for (j = 0; j < 1 << (16 - n); j++) { dl[(v << (16 - n)) + j] = n; di[(v << (16 - n)) + j] = i; } }
    ready = 1; }
/* b: bit data after the 8 byte header, n bytes. o[nb][64]: level per zigzag position, o[..][0] = DC. Returns bits used, or -1-block on bad data. *codes = MDEC halfwords */
X int v2_dec(const u8 *b, int n, int nb, s16 *o, int *codes, int *esc) {
    long p = 0; int k, c = 0, e = 0; init(); memset(o, 0, nb * 128);
#define W(q) ((q) + 1 < n ? (unsigned)(b[q] | b[(q) + 1] << 8) : 0u)
#define PEEK(m) ((((((unsigned long long)W(p >> 4 << 1) << 32) | ((unsigned long long)W((p >> 4 << 1) + 2) << 16) | W((p >> 4 << 1) + 4)) << (16 + (p & 15))) >> (64 - (m))))
    for (k = 0; k < nb; k++, o += 64) { int z = 0, v = (int)PEEK(10); p += 10; o[0] = (s16)((v ^ 512) - 512); c++;
        for (;;) { unsigned w = (unsigned)PEEK(16); if (p > n * 8L) return -1 - k;
            if (w >> 14 == 2) { p += 2; c++; break; }
            if (w >> 10 == 1) { int l; w = (unsigned)PEEK(22); l = w & 1023; l = (l ^ 512) - 512; z += (w >> 10 & 63) + 1; p += 22; if (z > 63 || !l) return -1 - k; o[z] = l; if ((l < 0 ? -l : l) < 64 && el[w >> 10 & 63][l < 0 ? -l : l]) e++; c++; continue; }
            if (!dl[w]) return -1 - k; { int i = di[w], m = dl[w]; z += T[i].r + 1; if (z > 63) return -1 - k; o[z] = PEEK(m + 1) & 1 ? -T[i].l : T[i].l; p += m + 1; c++; } } }
    *codes = c; *esc = e; return (int)p; }
/* returns bits written (the end mark not included), out must hold cap bytes; -1 if it does not fit */
X int v2_enc(const s16 *o, int nb, u8 *out, int cap, int *codes) {
    unsigned long long a = 0; int have = 0, q = 0, k, z, c = 0; long bits = 0; init();
#define PUT(v, m) do { a = a << (m) | ((v) & ((1ull << (m)) - 1)); have += (m); bits += (m); while (have >= 16) { unsigned w = (unsigned)(a >> (have - 16)) & 65535; if (q + 2 > cap) return -1; out[q++] = w & 255; out[q++] = w >> 8; have -= 16; } } while (0)
    for (k = 0; k < nb; k++, o += 64) { int run = 0; PUT(o[0], 10); c++;
        for (z = 1; z < 64; z++) { int l = o[z], m = l < 0 ? -l : l; if (!l) { run++; continue; }
            if (m < 64 && el[run][m]) { PUT(ec[run][m], el[run][m]); PUT(l < 0, 1); } else { PUT(1, 6); PUT(run, 6); PUT(l, 10); } run = 0; c++; }
        PUT(2, 2); c++; }
    k = (int)bits; PUT(0x1ff, 10); PUT(0, 16); *codes = c; return k; }
/* Make the frame smaller: levels move one step towards zero where that saves the most bits for the least visible error. err0[nb][64] = wanted value minus level,
   in steps of the quantiser; w[nb] = weight of a block. Applies every change whose error per saved bit is below lim. Returns the number of changes. */
static int bitsof(int run, int m) { return m == 0 ? 0 : m < 64 && el[run][m] ? el[run][m] + 1 : 22; }
X int v2_thin(const s16 *o, const float *t, const float *w, int nb, float lim, s16 *r) {
    int k, z, n = 0; init(); memcpy(r, o, nb * 128);
    for (k = 0; k < nb; k++, r += 64, t += 64) { int run = 0;
        for (z = 1; z < 64; z++) { int l = r[z], m = l < 0 ? -l : l, nx, save; float a, b; if (!l) { run++; continue; }
            if (m == 1) { int y = z + 1, q; while (y < 64 && !r[y]) y++; q = y < 64 ? (r[y] < 0 ? -r[y] : r[y]) : 0;
                save = bitsof(run, 1) + (q ? bitsof(y - z - 1, q) - bitsof(run + y - z, q) : 0); }
            else save = bitsof(run, m) - bitsof(run, m - 1);
            nx = l < 0 ? l + 1 : l - 1; a = t[z] - l; b = t[z] - nx;
            if (save > 0 && (b * b - a * a) * w[k] < lim * save) { r[z] = nx; n++; if (!nx) { run++; continue; } }
            run = 0; } }
    return n; }
