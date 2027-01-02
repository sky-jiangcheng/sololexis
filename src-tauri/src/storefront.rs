//! iOS App Store 地区（Storefront）自动探测，零新增依赖。
//!
//! 同一份 IPA 会分发到多个国家和地区，因此不能靠编译期开关区分「中国大陆区」。
//! 这里在 iOS 运行时直连 StoreKit 的 `SKStorefront.currentStorefront.countryCode`：
//! 返回 `"CN"` 即表示用户是从中国大陆 App Store 下载的，需要锁定已备案的通义千问。
//!
//! 非 iOS 平台返回 `None`（桌面端不受地区合规限制）。
//! 若 StoreKit 暂时取不到（例如越狱/测试环境），保守返回 `None`，不会误锁用户。

#[cfg(target_os = "ios")]
mod ios {
    use std::ffi::{c_char, c_void, CStr};

    #[link(name = "objc")]
    unsafe extern "C" {
        fn objc_getClass(name: *const c_char) -> *mut c_void;
        fn sel_registerName(name: *const c_char) -> *mut c_void;
        // 本模块只调用「两个参数」的消息发送，无需可变参数原型。
        fn objc_msgSend(receiver: *mut c_void, selector: *mut c_void) -> *mut c_void;
    }

    #[link(name = "StoreKit", kind = "framework")]
    unsafe extern "C" {}

    pub fn country_code() -> Option<String> {
        unsafe {
            let cls = objc_getClass(b"SKStorefront\0".as_ptr().cast::<c_char>());
            if cls.is_null() {
                return None;
            }
            let sel_current = sel_registerName(b"currentStorefront\0".as_ptr().cast::<c_char>());
            let storefront = objc_msgSend(cls, sel_current);
            if storefront.is_null() {
                return None;
            }
            let sel_country = sel_registerName(b"countryCode\0".as_ptr().cast::<c_char>());
            let ns_country = objc_msgSend(storefront, sel_country);
            if ns_country.is_null() {
                return None;
            }
            let sel_utf8 = sel_registerName(b"UTF8String\0".as_ptr().cast::<c_char>());
            let ptr = objc_msgSend(ns_country, sel_utf8) as *const c_char;
            if ptr.is_null() {
                return None;
            }
            CStr::from_ptr(ptr).to_str().ok().map(str::to_owned)
        }
    }
}

#[cfg(not(target_os = "ios"))]
fn country_code() -> Option<String> {
    None
}

#[cfg(target_os = "ios")]
use ios::country_code;

/// 是否来自中国大陆 App Store。
pub fn is_mainland() -> bool {
    country_code().as_deref() == Some("CN")
}
