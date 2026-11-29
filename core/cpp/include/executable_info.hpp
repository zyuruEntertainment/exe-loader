#pragma once

#ifdef __cplusplus
extern "C" {
#endif

/* PE validation / info */
int exe_is_valid_pe(const char* path);
const char* exe_architecture(const char* path);   /* "PE32", "PE32+", "unknown" */
int exe_subsystem(const char* path);              /* Windows subsystem id */
const char* exe_machine(const char* path);        /* e.g. "x86", "x86-64", "arm" */

#ifdef __cplusplus
}
#endif