// Prevents additional console window on Windows in release, DO NOT REMOVE!!
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

#[cfg(not(debug_assertions))]
use std::fs;
#[cfg(not(debug_assertions))]
use std::net::TcpStream;
#[cfg(not(debug_assertions))]
use std::process::Child;
#[cfg(not(debug_assertions))]
use std::sync::Mutex;
#[cfg(not(debug_assertions))]
use std::thread;
#[cfg(not(debug_assertions))]
use std::time::Duration;
#[cfg(not(debug_assertions))]
use tauri::Manager;

#[cfg(not(debug_assertions))]
struct BackendProcess(Mutex<Option<Child>>);

fn main() {
    tauri::Builder::default()
        .setup(|_app| {
            #[cfg(not(debug_assertions))]
            {
                let app = _app;
                let resource_dir = app.path().resource_dir()?;
                let app_data_dir = app.path().app_data_dir()?;

                // 确保用户数据目录存在
                if let Err(e) = fs::create_dir_all(&app_data_dir) {
                    eprintln!("[TAURI] Failed to create app_data_dir: {}", e);
                }

                // 将只读资源复制到可写数据目录（首次启动时）
                for filename in ["DataEngineer.csv", "api_key.txt"] {
                    let src = resource_dir.join(filename);
                    let dst = app_data_dir.join(filename);
                    if src.exists() && !dst.exists() {
                        if let Err(e) = fs::copy(&src, &dst) {
                            eprintln!("[TAURI] Failed to copy {}: {}", filename, e);
                        } else {
                            println!("[TAURI] Copied {} to app_data_dir.", filename);
                        }
                    }
                }

                let resource_path = resource_dir.join("backend_server.exe");
                println!("[TAURI] Backend path: {:?}", resource_path);

                let child = std::process::Command::new(&resource_path)
                    .env("APP_DATA_DIR", &app_data_dir)
                    .spawn()
                    .map_err(|e| {
                        eprintln!("[TAURI] Failed to start backend: {}", e);
                        e
                    })?;

                app.manage(BackendProcess(Mutex::new(Some(child))));
                println!("[TAURI] Backend process started.");

                // 在后台线程轮询等待后端 HTTP 端口就绪（最多 15 秒）
                thread::spawn(move || {
                    for _ in 0..30 {
                        thread::sleep(Duration::from_millis(500));
                        if TcpStream::connect("127.0.0.1:8000").is_ok() {
                            println!("[TAURI] Backend is ready (port 8000 open).");
                            return;
                        }
                    }
                    eprintln!("[TAURI] Backend health check timed out.");
                });
            }
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building tauri application")
        .run(|_app_handle, event| match event {
            tauri::RunEvent::ExitRequested { .. } => {
                #[cfg(not(debug_assertions))]
                {
                    if let Some(state) = _app_handle.try_state::<BackendProcess>() {
                        if let Ok(mut child) = state.0.lock() {
                            if let Some(mut c) = child.take() {
                                let _ = c.kill();
                                println!("[TAURI] Backend process killed on exit.");
                            }
                        }
                    }
                }
            }
            _ => {}
        });
}
