/* Standalone synthetic lab encoder. No operational aviation interfaces. */
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
bool gs_transform(uint8_t *, size_t, const uint8_t [32], bool);
int main(int argc, char **argv) {
    uint8_t key[32]={0};
    uint8_t data[4096];
    if (argc!=2 || strlen(argv[1])!=16) return 2;
    for (size_t i=0;i<8;i++) {
        unsigned int v;
        char pair[3]={argv[1][2*i],argv[1][2*i+1],0};
        if (strspn(pair,"0123456789abcdefABCDEF")!=2 || sscanf(pair,"%2x",&v)!=1) return 2;
        key[i]=(uint8_t)v;
    }
    size_t n=fread(data,1,sizeof data,stdin);
    if (ferror(stdin) || n%8 || (n==sizeof data && fgetc(stdin)!=EOF)) return 2;
    if (!gs_transform(data,n,key,false)) return 2;
    for (size_t i=0;i<n;i++) printf("%02x",(unsigned)data[i]);
    puts("");
    return 0;
}
