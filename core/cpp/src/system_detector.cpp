#include "system_detector.hpp"

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string>
#include <sys/utsname.h>
#include <unistd.h>

static std::string g_buf;

static const char* hold(const std::string& s) {
    g_buf = s;
    return g_buf.c_str();
}

const char* sys_os_name(void) {
    std::ifstream f("/etc/os-release");
    std::string line;
    std::string name;
    while (std::getline(f, line)) {
        if (line.rfind("PRETTY_NAME=", 0) == 0) {
            name = line.substr(12);
            if (!name.empty() && name.front() == '"') name.erase(0, 1);
            if (!name.empty() && name.back() == '"') name.pop_back();
            break;
        }
    }
    if (name.empty()) {
        struct utsname u;
        if (uname(&u) == 0) name = u.sysname;
        else name = "Unknown";
    }
    return hold(name);
}

const char* sys_kernel_version(void) {
    struct utsname u;
    if (uname(&u) == 0) return hold(u.release);
    return hold("unknown");
}

int sys_is_debian_based(void) {
    // Check for dpkg
    if (access("/usr/bin/dpkg", X_OK) == 0) return 1;
    std::ifstream f("/etc/os-release");
    std::string line;
    while (std::getline(f, line)) {
        if (line.rfind("ID_LIKE=", 0) == 0 && line.find("debian") != std::string::npos) return 1;
        if (line == "ID=debian" || line == "ID=ubuntu") return 1;
    }
    return 0;
}

static const char* CANDIDATES[] = {
    "/usr/bin/wine", "/usr/bin/wine64", "/usr/bin/wine32",
    "/usr/local/bin/wine", "/opt/wine/bin/wine", nullptr
};

const char* wine_find_binary(void) {
    for (int i = 0; CANDIDATES[i]; ++i) {
        if (access(CANDIDATES[i], X_OK) == 0) return hold(CANDIDATES[i]);
    }
    // try PATH via which
    FILE* p = popen("command -v wine 2>/dev/null", "r");
    if (p) {
        char buf[512];
        if (fgets(buf, sizeof(buf), p)) {
            std::string s(buf);
            // trim
            while (!s.empty() && (s.back() == '\n' || s.back() == '\r')) s.pop_back();
            pclose(p);
            if (!s.empty() && access(s.c_str(), X_OK) == 0) return hold(s);
        } else {
            pclose(p);
        }
    }
    return hold("");
}

int wine_is_installed(void) {
    const char* b = wine_find_binary();
    return (b && b[0] != '\0') ? 1 : 0;
}

const char* wine_get_version(const char* binary) {
    if (!binary || !binary[0]) return hold("");
    std::string cmd = std::string("\"") + binary + "\" --version 2>&1";
    FILE* p = popen(cmd.c_str(), "r");
    if (!p) return hold("");
    char buf[512];
    std::string out;
    while (fgets(buf, sizeof(buf), p)) out += buf;
    pclose(p);
    // trim
    while (!out.empty() && (out.back() == '\n' || out.back() == '\r')) out.pop_back();
    return hold(out);
}