// Build: cc -O2 -o ~/.config/waybar/scripts/memory memory.c
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    char line[128];

    for (;;) {
        FILE *f = fopen("/proc/meminfo", "r");
        if (f) {
            unsigned long total_kb = 0, avail_kb = 0;
            int found = 0;

            while (fgets(line, sizeof(line), f)) {
                if (sscanf(line, "MemTotal: %lu kB", &total_kb) == 1) {
                    found |= 1;
                } else if (sscanf(line, "MemAvailable: %lu kB", &avail_kb) == 1) {
                    found |= 2;
                }
                if (found == 3) break;
            }
            fclose(f);

            if (total_kb > 0 && total_kb >= avail_kb) {
                unsigned long used_kb = total_kb - avail_kb;
                unsigned long pct = (used_kb * 100 + total_kb / 2) / total_kb;
                double total_gb = total_kb / 1048576.0;

                if (used_kb < 1048576UL) {
                    unsigned long used_mb = (used_kb + 512) / 1024;
                    printf("{\"text\":\"\xee\xbf\x85  %luM\",\"tooltip\":\"%luMiB / %.1fGiB (%lu%%)\"}\n",
                           used_mb, used_mb, total_gb, pct);
                } else {
                    double used_gb = used_kb / 1048576.0;
                    printf("{\"text\":\"\xee\xbf\x85  %.1fG\",\"tooltip\":\"%.1fGiB / %.1fGiB (%lu%%)\"}\n",
                           used_gb, used_gb, total_gb, pct);
                }
                fflush(stdout);
            }
        }
        sleep(5);
    }
    return 0;
}
