#pragma once

#ifdef __cplusplus
extern "C" {
#endif

/* Operating system info */
const char* sys_os_name(void);
const char* sys_kernel_version(void);
int sys_is_debian_based(void);

/* Wine detection */
int wine_is_installed(void);
const char* wine_find_binary(void);
const char* wine_get_version(const char* binary);

#ifdef __cplusplus
}
#endif