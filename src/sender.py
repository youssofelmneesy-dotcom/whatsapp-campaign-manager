import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Callable
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


def _wait_until_wa_ready(page, timeout_ms: int = 180_000):
    deadline = time.time() + (timeout_ms / 1000.0)
    selectors = [
        "div[id='pane-side']",
        "div[aria-label='Chat list']",
        "div[aria-label='قائمة الدردشات']",
        "div[contenteditable='true'][data-tab='3']",
        "button[aria-label='New chat']",
        "button[aria-label='دردشة جديدة']",
        "header",
    ]
    while time.time() < deadline:
        for sel in selectors:
            try:
                if page.locator(sel).first.is_visible(timeout=350):
                    return True
            except Exception:
                pass
        time.sleep(0.4)
    raise PlaywrightTimeoutError("لم يتم اكتشاف تسجيل الدخول داخل WhatsApp Web.")


def _open_chat_fast(page, clean_phone: str):
    """
    يحاول فتح الشات عبر رابط داخلي في الـ DOM لتقليل إعادة تحميل الصفحة الكاملة،
    ويرجع لـ page.goto كـ fallback موثوق.
    """
    target_url = f"https://web.whatsapp.com/send?phone={clean_phone}"
    try:
        page.evaluate(
            """(url) => {
                const a = document.createElement('a');
                a.href = url;
                a.rel = 'noopener noreferrer';
                document.body.appendChild(a);
                a.click();
                a.remove();
            }""",
            target_url,
        )
        page.locator("footer div[contenteditable='true']").first.wait_for(
            state="visible", timeout=8_000
        )
        return
    except Exception:
        pass

    page.goto(target_url, wait_until="domcontentloaded")
    page.locator("footer div[contenteditable='true']").first.wait_for(
        state="visible", timeout=30_000
    )


def _insert_multiline_text(page, input_box, text: str):
    """يكتب النص دفعة واحدة عبر insert_text مع الحفاظ على الأسطر والـ Emojis."""
    input_box.click()
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line:
            page.keyboard.insert_text(line)
        if i < len(lines) - 1:
            page.keyboard.down("Shift")
            page.keyboard.press("Enter")
            page.keyboard.up("Shift")


def _wait_message_dispatched(page, input_box, timeout_s: float = 4.0):
    """انتظار ذكي قصير حتى يفرغ مربع الإدخال أو يظهر زر الإرسال كحالة مستقرة."""
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            content = (input_box.inner_text() or "").strip()
            if content == "":
                return True
        except Exception:
            return True
        time.sleep(0.15)
    return False


def _send_text_on_page(
    page,
    phone: str,
    text: str,
    min_delay: float,
    max_delay: float,
):
    clean_phone = "".join(ch for ch in str(phone) if ch.isdigit())
    _open_chat_fast(page, clean_phone)

    invalid_popup = page.locator(
        "div[data-animate-modal-popup='true']:has-text('invalid'), "
        "div[data-animate-modal-popup='true']:has-text('غير صالح')"
    )
    if invalid_popup.count() > 0:
        raise RuntimeError("الرقم غير مسجل أو غير صالح على WhatsApp")

    input_box = page.locator(
        "footer div[contenteditable='true'], "
        "div[contenteditable='true'][data-tab='10']"
    ).first
    input_box.wait_for(state="visible", timeout=25_000)

    _insert_multiline_text(page, input_box, text)

    send_selectors = [
        "button[aria-label='Send']",
        "button[aria-label='إرسال']",
        "div[aria-label='Send'][role='button']",
        "div[aria-label='إرسال'][role='button']",
        "span[data-icon='send']",
        "span[data-icon='wds-ic-send']",
    ]

    clicked = False
    for sel in send_selectors:
        try:
            btn = page.locator(sel).first
            if btn.is_visible(timeout=300):
                btn.click(timeout=3_000)
                clicked = True
                break
        except Exception:
            pass

    if not clicked:
        page.keyboard.press("Enter")

    _wait_message_dispatched(page, input_box, timeout_s=3.0)

    low = max(0.0, min(min_delay, max_delay))
    high = max(low, max_delay)
    if high > 0:
        time.sleep(random.uniform(low, high))


def _configure_routes(context, block_heavy_assets: bool):
    if not block_heavy_assets:
        return

    def handle_route(route):
        req = route.request
        if req.resource_type in ("media", "font"):
            route.abort()
            return
        route.continue_()

    context.route("**/*", handle_route)


def _worker_for_account(
    acc: str,
    acc_dir: Path,
    chunk: list[dict],
    default_text: str,
    min_delay: float,
    max_delay: float,
    headless: bool,
    channel: str,
    tabs_per_account: int,
    block_heavy_assets: bool,
    on_result: Callable[[dict], None] | None,
) -> list[dict]:
    acc_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []

    with sync_playwright() as p:
        launch_kwargs = {
            "user_data_dir": str(acc_dir),
            "headless": headless,
            "args": ["--disable-blink-features=AutomationControlled"],
        }
        if channel:
            launch_kwargs["channel"] = channel

        context = p.chromium.launch_persistent_context(**launch_kwargs)
        _configure_routes(context, block_heavy_assets)

        main_page = context.pages[0] if context.pages else context.new_page()
        main_page.goto("https://web.whatsapp.com", wait_until="domcontentloaded")

        print(f"⏳ [{acc}] اعمل Scan للـ QR Code لو أول مرة (معاك 3 دقائق)...")
        try:
            _wait_until_wa_ready(main_page, timeout_ms=180_000)
            print(f"✅ [{acc}] جاهز! هيبدأ يبعت {len(chunk)} رسالة على {tabs_per_account} Tab.")
        except PlaywrightTimeoutError:
            print(f"⚠️ [{acc}] انتهى وقت تسجيل الدخول.")
            context.close()
            failed_rows = [
                {
                    "Phone": item["Phone"],
                    "Account": acc,
                    "Status": "FAILED",
                    "Error": "QR login timeout",
                }
                for item in chunk
            ]
            for row in failed_rows:
                if on_result:
                    on_result(row)
            return failed_rows

        pages = [main_page]
        for _ in range(max(1, tabs_per_account) - 1):
            extra_page = context.new_page()
            extra_page.goto("https://web.whatsapp.com", wait_until="domcontentloaded")
            pages.append(extra_page)

        def run_on_tab(tab_page, item):
            phone = item["Phone"]
            text = (item.get("Message") or "").strip() or default_text
            try:
                _send_text_on_page(tab_page, phone, text, min_delay, max_delay)
                row = {"Phone": phone, "Account": acc, "Status": "SENT", "Error": ""}
                print(f"✅ [{acc}] تم الإرسال إلى {phone}")
            except Exception as e:
                err_msg = str(e).splitlines()[0]
                row = {"Phone": phone, "Account": acc, "Status": "FAILED", "Error": err_msg}
                print(f"❌ [{acc}] فشل الإرسال إلى {phone}: {err_msg}")
            if on_result:
                on_result(row)
            return row

        with ThreadPoolExecutor(max_workers=len(pages)) as tab_pool:
            futures = [
                tab_pool.submit(run_on_tab, pages[idx % len(pages)], item)
                for idx, item in enumerate(chunk)
            ]
            for fut in as_completed(futures):
                results.append(fut.result())

        context.close()

    return results


class WhatsAppMultiAccountSender:
    def __init__(
        self,
        accounts: list[str],
        profiles_dir: str | Path = "data/wa_profiles",
        headless: bool = False,
        channel: str = "chrome",
        tabs_per_account: int = 1,
        block_heavy_assets: bool = False,
    ):
        self.accounts = accounts
        self.profiles_dir = Path(profiles_dir).resolve()
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        self.headless = headless
        self.channel = channel
        self.tabs_per_account = max(1, tabs_per_account)
        self.block_heavy_assets = block_heavy_assets

    def send_text_campaign(
        self,
        contacts: list[dict],
        message: str = "",
        min_delay: float = 0.8,
        max_delay: float = 2.2,
        on_result: Callable[[dict], None] | None = None,
    ) -> list[dict]:
        if not self.accounts:
            raise RuntimeError("مفيش حسابات محددة للإرسال.")

        chunks: list[list[dict]] = [[] for _ in self.accounts]
        for idx, item in enumerate(contacts):
            chunks[idx % len(self.accounts)].append(item)

        all_results: list[dict] = []
        with ThreadPoolExecutor(max_workers=len(self.accounts)) as acc_pool:
            futures = [
                acc_pool.submit(
                    _worker_for_account,
                    acc,
                    self.profiles_dir / acc,
                    chunk,
                    message,
                    min_delay,
                    max_delay,
                    self.headless,
                    self.channel,
                    self.tabs_per_account,
                    self.block_heavy_assets,
                    on_result,
                )
                for acc, chunk in zip(self.accounts, chunks)
                if chunk
            ]
            for fut in as_completed(futures):
                all_results.extend(fut.result())

        return all_results
    
    