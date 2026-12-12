#pragma once
#include <cassert>
#define ATLASSERT(expr) assert(expr)
namespace ATL {
class CComAutoCriticalSection {
    CRITICAL_SECTION cs;
public:
    CComAutoCriticalSection() { InitializeCriticalSection(&cs); }
    ~CComAutoCriticalSection() { DeleteCriticalSection(&cs); }
    CComAutoCriticalSection(const CComAutoCriticalSection&) = delete;
    void Lock() { EnterCriticalSection(&cs); }
    void Unlock() { LeaveCriticalSection(&cs); }
};
// The ADB DLLs have no COM classes or ATL object map.
template<typename T> class CAtlDllModuleT {
public:
    BOOL DllMain(DWORD, LPVOID) { return TRUE; }
};
}
