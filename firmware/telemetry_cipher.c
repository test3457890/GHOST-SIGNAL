/* Independently written educational implementation of a weak XOR chain.
 * Not suitable for real communications. No embedded operational secrets.
 * Caller supplies an aligned buffer, key and length.
 */
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include <string.h>

bool gs_transform(uint8_t *data, size_t length, const uint8_t key[32],
                  bool decrypt) {
    const size_t width = 8;
    uint8_t previous[8] = {'1','8','2','7','3','6','4','5'};
    if (!data || !key || length % width != 0) return false;
    for (size_t offset = 0; offset < length; offset += width) {
        for (size_t j = 0; j < width; ++j) {
            uint8_t input = data[offset + j];
            uint8_t output = input ^ key[j % 32] ^ previous[j];
            data[offset + j] = output;
            previous[j] = decrypt ? input : output;
        }
    }
    return true;
}
