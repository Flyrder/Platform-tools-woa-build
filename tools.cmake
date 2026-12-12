set(CMAKE_CXX_STANDARD 23)
function(add_sources target directory)
  foreach(f IN LISTS ARGN)
    target_sources(${target} PRIVATE src/${directory}/${f})
  endforeach()
endfunction()

add_executable(hprof-conv src/hprof/HprofConv.c)
set(sql src/sqlite/sqlite-autoconf-3500600)
add_executable(sqlite3 ${sql}/shell.c ${sql}/sqlite3.c)
target_compile_definitions(sqlite3 PRIVATE NO_ANDROID_FUNCS SQLITE_ENABLE_FTS3 SQLITE_ENABLE_FTS4 SQLITE_ENABLE_FTS5 SQLITE_ENABLE_RTREE SQLITE_ENABLE_COLUMN_METADATA)
file(GLOB png_src src/png/png*.c)
list(FILTER png_src EXCLUDE REGEX "pngtest.c")
configure_file(src/png/scripts/pnglibconf.h.prebuilt pnglibconf.h COPYONLY)
add_executable(etc1tool src/etc1tool/etc1tool.cpp src/etc1/libs/ETC1/etc1.cpp ${png_src})
target_include_directories(etc1tool PRIVATE src/etc1/include src/png ${CMAKE_BINARY_DIR})
target_compile_definitions(etc1tool PRIVATE PNG_ARM_NEON_OPT=0)
target_link_libraries(etc1tool PRIVATE compression)

file(GLOB api src/usb/api/*.cpp)
list(FILTER api EXCLUDE REGEX "adb_api_instance.cpp")
file(GLOB winusb_src src/usb/winusb/*.cpp)
add_library(AdbWinApi SHARED ${api})
add_library(AdbWinUsbApi SHARED ${winusb_src})
foreach(t AdbWinApi AdbWinUsbApi)
  set_target_properties(${t} PROPERTIES PREFIX "")
  target_include_directories(${t} PRIVATE compat/usb src/usb/api)
  target_compile_definitions(${t} PRIVATE UNICODE _UNICODE)
  target_compile_options(${t} PRIVATE -fms-extensions)
  target_link_libraries(${t} PRIVATE setupapi uuid ole32)
endforeach()
target_compile_definitions(AdbWinApi PRIVATE ADBWIN_EXPORTS)
target_compile_definitions(AdbWinUsbApi PRIVATE ADBWINUSB_EXPORTS)
target_link_libraries(AdbWinUsbApi PRIVATE AdbWinApi winusb)

add_library(usb STATIC)
add_sources(usb libusb/libusb core.c descriptor.c hotplug.c io.c sync.c strerror.c
  os/events_windows.c os/threads_windows.c os/windows_common.c os/windows_usbdk.c os/windows_winusb.c)
target_include_directories(usb PRIVATE src/libusb/libusb src/libusb/libusb/os src/libusb/windows)

add_library(android STATIC)
add_sources(android libbase chrono_utils.cpp file.cpp hex.cpp logging.cpp mapped_file.cpp parsebool.cpp
  parsenetaddress.cpp posix_strerror_r.cpp process.cpp properties.cpp result.cpp stringprintf.cpp
  strings.cpp threads.cpp errors_windows.cpp utf8.cpp)
add_sources(android core/libcutils sockets.cpp socket_inaddr_any_server_windows.cpp
  socket_network_client_windows.cpp sockets_windows.cpp strlcpy.c)
add_sources(android logging/liblog log_event_list.cpp log_event_write.cpp logger_name.cpp
  logger_read.cpp logger_write.cpp properties.cpp logprint.cpp)
add_sources(android libziparchive zip_archive.cc zip_archive_stream_entry.cc zip_cd_entry_map.cc zip_error.cpp zip_writer.cc)
add_sources(android core/libutils/binder Unicode.cpp Errors.cpp SharedBuffer.cpp String16.cpp String8.cpp VectorImpl.cpp)
add_sources(android core/libutils FileMap.cpp misc.cpp)
add_sources(android incfs map_ptr.cpp)
add_sources(android androidfw ResourceTypes.cpp ZipFileRO.cpp)
add_sources(android core diagnose_usb/diagnose_usb.cpp libcrypto_utils/android_pubkey.cpp)
target_compile_definitions(android PRIVATE _POSIX_THREAD_SAFE_FUNCTIONS LIBLOG_LOG_TAG=1006 FAKE_LOG_DEVICE=1 ZLIB_CONST)
target_compile_definitions(android PUBLIC WIN32_LEAN_AND_MEAN _FILE_OFFSET_BITS=64 _LARGEFILE64_SOURCE _GNU_SOURCE)
target_include_directories(android PUBLIC compat ${CMAKE_BINARY_DIR}/gen src/usb/api
  src/libbase/include src/logging/liblog/include src/core/libutils/include src/core/libcutils/include
  src/core/diagnose_usb/include src/core/libcrypto_utils/include src/libziparchive/include
  src/libziparchive/incfs_support/include src/androidfw/include src/incfs/include src/boringssl/third_party/googletest/googletest/include src/boringssl/include)
target_link_libraries(android PUBLIC fmt compression crypto ws2_32 AdbWinApi)

add_executable(fastboot)
add_sources(fastboot core/fastboot bootimg_utils.cpp fastboot.cpp fastboot_driver.cpp filesystem.cpp
  fs.cpp h2h_workaround.cpp main.cpp socket.cpp storage.cpp super_flash_helper.cpp task.cpp tcp.cpp
  udp.cpp vendor_boot_img_utils.cpp util.cpp usb_windows.cpp)
target_link_libraries(fastboot PRIVATE sparse)
add_sources(fastboot fs_mgr/liblp builder.cpp super_layout_builder.cpp images.cpp partition_opener.cpp
  property_fetcher.cpp reader.cpp utility.cpp writer.cpp)
target_include_directories(fastboot PRIVATE src/core/libsparse/include src/mkbootimg/include/bootimg
  src/fs_mgr/liblp/include src/fs_mgr/libstorage_literals src/avb src/extras/include)
target_compile_definitions(fastboot PRIVATE USE_F2FS)
target_link_libraries(fastboot PRIVATE android)

file(GLOB proto_src ${CMAKE_BINARY_DIR}/gen/*.pb.cc ${CMAKE_BINARY_DIR}/gen/fastdeploy/proto/*.pb.cc)
add_executable(adb ${proto_src})
add_sources(adb adb adb.cpp adb_io.cpp adb_listeners.cpp adb_mdns.cpp adb_trace.cpp adb_unique_fd.cpp
  adb_utils.cpp apacket_reader.cpp fdevent/fdevent.cpp fdevent/fdevent_poll.cpp services.cpp sockets.cpp
  socket_spec.cpp sysdeps/env.cpp sysdeps/errno.cpp transport.cpp transport_fd.cpp types.cpp
  sysdeps_win32.cpp sysdeps/win32/errno.cpp sysdeps/win32/stat.cpp shell_service_protocol.cpp
  crypto/key.cpp crypto/rsa_2048_key.cpp crypto/x509_generator.cpp tls/adb_ca_list.cpp tls/tls_connection.cpp
  pairing_auth/aes_128_gcm.cpp pairing_auth/pairing_auth.cpp pairing_connection/pairing_connection.cpp)
add_sources(adb adb/client adb_client.cpp bugreport.cpp commandline.cpp file_sync_client.cpp main.cpp
  console.cpp adb_install.cpp line_printer.cpp fastdeploy.cpp incremental.cpp incremental_server.cpp
  incremental_utils.cpp blame_kill.cpp adbmdns/adbmdns.cpp adbusb/adb_usb_connection.cpp
  adbusb/adb_usb_descriptors.cpp auth.cpp adb_wifi.cpp detach.cpp discovered_services.cpp mdns_tracker.cpp
  usb_libusb.cpp usb_libusb_device.cpp usb_libusb_hotplug.cpp usb_libusb_inhouse_hotplug.cpp
  transport_emulator.cpp mdns_utils.cpp transport_mdns.cpp transport_usb.cpp pairing/pairing_client.cpp
  usb_windows.cpp adbusb/windows.cpp)
add_sources(adb adb/fastdeploy/deploypatchgenerator apk_archive.cpp patch_utils.cpp deploy_patch_generator.cpp)
target_compile_definitions(adb PRIVATE ADB_HOST=1 UNICODE=1 _UNICODE=1 _POSIX_SOURCE)
target_include_directories(adb PRIVATE src/adb src/adb/crypto/include src/adb/pairing_auth/include
  src/adb/pairing_connection/include src/adb/tls/include src/libusb)
target_link_options(adb PRIVATE -municode)
set(cargo_home "$ENV{CARGO_HOME}")
if(NOT cargo_home)
  set(cargo_home "$ENV{USERPROFILE}/.cargo")
endif()
file(TO_CMAKE_PATH "${cargo_home}" cargo_home)
file(GLOB rust_win "${cargo_home}/registry/src/*/windows_aarch64_gnullvm-0.52.6/lib/libwindows.0.52.0.a")
target_link_libraries(adb PRIVATE android ssl libprotobuf usb
  ${CMAKE_BINARY_DIR}/rust/aarch64-pc-windows-gnullvm/release/libzeroconf.a ${rust_win}
  dbghelp gdi32 iphlpapi userenv ws2_32 cfgmgr32 ole32 setupapi user32 winusb ntdll fwpuclnt)
include(filesystems.cmake)

set_source_files_properties(src/androidfw/ResourceTypes.cpp src/androidfw/ZipFileRO.cpp src/adb/client/fastdeploy.cpp PROPERTIES INCLUDE_DIRECTORIES "${CMAKE_SOURCE_DIR}/src/core/libsystem/include")
add_sources(android androidfw LocaleData.cpp LocaleDataLookup.cpp TypeWrappers.cpp)
add_sources(android core/libutils Threads.cpp)
set_source_files_properties(src/core/libutils/Threads.cpp src/androidfw/LocaleData.cpp src/androidfw/LocaleDataLookup.cpp src/androidfw/TypeWrappers.cpp PROPERTIES INCLUDE_DIRECTORIES "${CMAKE_SOURCE_DIR}/src/core/libsystem/include")
add_sources(android core/libutils Timers.cpp binder/RefBase.cpp binder/StrongPointer.cpp)
