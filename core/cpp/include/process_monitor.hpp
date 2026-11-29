#pragma once

#ifdef __cplusplus
extern "C" {
#endif

/* Returns a JSON array string of processes: [{"pid":..,"cmdline":".."}] */
const char* proc_list_json(void);
/* Returns JSON array of wine-related processes only */
const char* proc_list_wine_json(void);
int proc_kill(int pid, int sig);
int proc_is_alive(int pid);

#ifdef __cplusplus
}
#endif