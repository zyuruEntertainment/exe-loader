#include "executable_info.hpp"

#include <cstdio>
#include <cstdint>
#include <cstring>
#include <string>

static std::string g_buf;

static const char* hold(const std::string& s) {
    g_buf = s;
    return g_buf.c_str();
}

static bool read_at(FILE* f, long off, void* dst, size_t n) {
    if (fseek(f, off, SEEK_SET) != 0) return false;
    return fread(dst, 1, n, f) == n;
}

int exe_is_valid_pe(const char* path) {
    if (!path || !path[0]) return 0;
    FILE* f = fopen(path, "rb");
    if (!f) return 0;
    unsigned char dos[64];
    if (!read_at(f, 0, dos, 64)) { fclose(f); return 0; }
    if (dos[0] != 'M' || dos[1] != 'Z') { fclose(f); return 0; }
    uint32_t e_lfanew;
    memcpy(&e_lfanew, dos + 60, 4);
    // NT signature
    uint32_t sig;
    if (!read_at(f, e_lfanew, &sig, 4)) { fclose(f); return 0; }
    if (sig != 0x00004550) { fclose(f); return 0; }
    fclose(f);
    return 1;
}

const char* exe_architecture(const char* path) {
    if (!exe_is_valid_pe(path)) return hold("unknown");
    FILE* f = fopen(path, "rb");
    if (!f) return hold("unknown");
    unsigned char dos[64];
    read_at(f, 0, dos, 64);
    uint32_t e_lfanew; memcpy(&e_lfanew, dos + 60, 4);
    // COFF header starts after signature (4 bytes)
    uint16_t machine;
    read_at(f, e_lfanew + 4, &machine, 2);
    uint16_t magic;
    // optional header starts at e_lfanew + 4 (COFF 20) + 20? Actually COFF header is 20 bytes.
    read_at(f, e_lfanew + 4 + 20, &magic, 2);
    fclose(f);
    if (magic == 0x10b) return hold("PE32");
    if (magic == 0x20b) return hold("PE32+");
    return hold("unknown");
}

const char* exe_machine(const char* path) {
    if (!exe_is_valid_pe(path)) return hold("unknown");
    FILE* f = fopen(path, "rb");
    if (!f) return hold("unknown");
    unsigned char dos[64];
    read_at(f, 0, dos, 64);
    uint32_t e_lfanew; memcpy(&e_lfanew, dos + 60, 4);
    uint16_t machine;
    read_at(f, e_lfanew + 4, &machine, 2);
    fclose(f);
    switch (machine) {
        case 0x14c: return hold("x86");
        case 0x8664: return hold("x86-64");
        case 0x1c0: return hold("arm");
        case 0xaa64: return hold("arm64");
        case 0x14d: return hold("i860");
        default: return hold("unknown");
    }
}

int exe_subsystem(const char* path) {
    if (!exe_is_valid_pe(path)) return 0;
    FILE* f = fopen(path, "rb");
    if (!f) return 0;
    unsigned char dos[64];
    read_at(f, 0, dos, 64);
    uint32_t e_lfanew; memcpy(&e_lfanew, dos + 60, 4);
    uint16_t magic;
    // optional header at e_lfanew + 24
    read_at(f, e_lfanew + 24, &magic, 2);
    // subsystem at optional offset 68
    uint16_t subsystem = 0;
    read_at(f, e_lfanew + 24 + 68, &subsystem, 2);
    fclose(f);
    return subsystem;
}