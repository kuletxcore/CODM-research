/* T-95: independent, synthetic binary32 experiment for E-0455. No game inputs.
 * Build: cc -std=c11 -O2 -fno-fast-math -ffp-contract=off scripts/range_offset_census.c -o workspace/range-census
 */
#include <float.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#if FLT_RADIX != 2 || FLT_MANT_DIG != 24 || FLT_MAX_EXP != 128 || FLT_EVAL_METHOD != 0 || defined(__FAST_MATH__)
#error This comparison requires binary32 arithmetic without excess precision or fast-math.
#endif
_Static_assert(sizeof(float) == sizeof(uint32_t), "expected a 32-bit float");

static uint32_t word(float x) {
    uint32_t w;
    memcpy(&w, &x, sizeof(w));
    return w;
}

int main(void) {
    unsigned pairs = 0, changed = 0;
    uint32_t max_steps = 0;
    for (int l = 0; l < 1000; ++l) {
        const float lo = (float)l / 1000.0f;
        for (int h = l + 1; h <= 1000; ++h) {
            const float hi = (float)h / 1000.0f;
            const float width = hi - lo;
            const float rounded_slope = 1.0f / width;
            const uint32_t direct = word(-lo / width);
            const uint32_t reused = word(-lo * rounded_slope);
            /* Both offsets have the same sign and are finite. Word distance
             * counts representable float32 steps, including the -0 case. */
            const uint32_t steps = direct >= reused ? direct - reused : reused - direct;
            ++pairs;
            changed += steps != 0;
            if (steps > max_steps) max_steps = steps;
            if (l == 625 && h == 1000) {
                printf("625..1000: direct=%08" PRIx32 " reused=%08" PRIx32 "\n", direct, reused);
                if (direct != 0xbfd55555u || reused != 0xbfd55556u) return 1;
            }
        }
    }
    printf("ordered pairs=%u; changed=%u; max float32 steps=%" PRIu32 "\n", pairs, changed, max_steps);
    return !(pairs == 500500 && changed == 130880 && max_steps == 1);
}
