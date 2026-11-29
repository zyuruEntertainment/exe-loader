#include "process_monitor.hpp"

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <dirent.h>
#include <fstream>
#include <sstream>
#include <string>
#include <sys/types.h>
#include <signal.h>
#include <unistd.h>

static std::string g_buf;

static const char* hold(const std::string& s) {
    g_buf = s;
    return g_buf.c_str();
}

static std::string escape_json(const std::string& s) {
    std::string out;
    for (char c : s) {
        switch (c) {
            case '"': out += "\\\""; break;
            case '\\': out += "\\\\"; break;
            case '\n': out += "\\n"; break;
            case '\r': out += "\\r"; break;
            case '\t': out += "\\t"; break;
            default:
                if ((unsigned char)c < 0x20) {
                    char buf[8];
                    snprintf(buf, sizeof(buf), "\\u%04x", c);
                    out += buf;
                } else {
                    out += c;
                }
        }
    }
    return out;
}

static std::string read_cmdline(int pid) {
    std::ifstream f("/proc/" + std::to_string(pid) + "/cmdline", std::ios::binary);
    if (!f) return "";
    std::string content((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
    // replace nulls with spaces
    for (char& c : content) if (c == '\0') c = ' ';
    // trim trailing
    while (!content.empty() && content.back() == ' ') content.pop_back();
    return content;
}

static std::string build_list(bool wine_only) {
    std::ostringstream os;
    os << "[";
    DIR* d = opendir("/proc");
    if (!d) return "[]";
    struct dirent* ent;
    bool first = true;
    while ((ent = readdir(d)) != nullptr) {
        // numeric dir
        char* endp = nullptr;
        long pid = strtol(ent->d_name, &endp, 10);
        if (endp == ent->d_name || *endp != '\0' || pid <= 0) continue;
        std::string cmd = read_cmdline((int)pid);
        if (cmd.empty()) continue;
        if (wine_only) {
            if (cmd.find("wine") == std::string::npos) continue;
        }
        if (!first) os << ",";
        first = false;
        os << "{\"pid\":" << pid << ",\"cmdline\":\"" << escape_json(cmd) << "\"}";
    }
    closedir(d);
    os << "]";
    return os.str();
}

const char* proc_list_json(void) {
    return hold(build_list(false));
}

const char* proc_list_wine_json(void) {
    return hold(build_list(true));
}

int proc_kill(int pid, int sig) {
    if (pid <= 0) return -1;
    if (kill((pid_t)pid, sig) == 0) return 0;
    return -1;
}

int proc_is_alive(int pid) {
    if (pid <= 0) return 0;
    return (kill((pid_t)pid, 0) == 0) ? 1 : 0;
}