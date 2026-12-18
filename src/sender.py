import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


def _wait_until_wa_ready(page, timeout_ms: int = 180_000):
    """ينتظر حتى يتم تسجيل الدخول في WhatsApp Web وظهور واجهة الشات."""
    start = time.time()
    deadline = start + (timeout_ms / 1000.0)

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
                if page.locator(sel).first.is_visible(timeout=400):
                    return True
            except Exception:
                pass
        time.sleep(0.5)

    raise PlaywrightTimeoutError("لم يتم اكتشاف تسجيل الدخول داخل WhatsApp Web.")


def _send_on_page(page, phone: str, image_path: Path, caption: str, delay: float):
    """يبعت صورة واحدة لرقم واحد على page محددة."""
    clean_phone = "".join(ch for ch in str(phone) if ch.isdigit())
    url = f"https://web.whatsapp.com/send?phone={clean_phone}"
    page.goto(url, wait_until="domcontentloaded")

    # انتظار ظهور مربع الكتابة في الفوتر
    page.wait_for_selector(
        "footer div[contenteditable='true']",
        timeout=30_000,
    )

    # الضغط على زرار المرفقات
    attach_btn = page.locator(
        "footer button[title='Attach'], "
        "footer button[aria-label='Attach'], "
        "footer button[aria-label='إرفاق'], "
        "footer div[aria-label='Attach'][role='button'], "
        "footer div[aria-label='إرفاق'][role='button'], "
        "footer span[data-icon='plus'], "
        "footer span[data-icon='attach-menu-plus'], "
        "footer span[data-icon='clip']"
    ).first
    attach_btn.wait_for(state="visible", timeout=15_000)
    attach_btn.click()

    # رفع الصورة
    file_input = page.locator("input[type='file']").first
    file_input.set_input_files(str(image_path))

    if caption:
        caption_box = page.locator(
            "div[contenteditable='true'][data-tab='10'], "
            "div[contenteditable='true'][aria-label*='caption' i], "
            "div[contenteditable='true'][aria-label*='Add a caption' i], "
            "div[contenteditable='true'][aria-label*='تعليق' i], "
            "div[contenteditable='true'][aria-label*='إضافة' i]"
        ).first
        caption_box.wait_for(state="visible", timeout=12_000)
        caption_box.fill(caption)
        time.sleep(0.3)
    else:
        time.sleep(0.8)

    # الضغط على زر الإرسال أو Enter
    send_selectors = [
        "div[aria-label='Send'][role='button']",
        "button[aria-label='Send']",
        "div[aria-label='إرسال'][role='button']",
        "button[aria-label='إرسال']",
        "span[data-icon='send']",
        "span[data-icon='wds-ic-send']",
        "div[aria-label='Send']",
        "div[aria-label='إرسال']",
        "[data-testid='send']",
    ]

    clicked = False
    for sel in send_selectors:
        try:
            loc = page.locator(sel).first
            if loc.is_visible(timeout=350):
                loc.click(timeout=4_000)
                clicked = True
                break
        except Exception:
            pass

    if not clicked:
        page.keyboard.press("Enter")

    if delay > 0:
        time.sleep(delay)


def _worker_for_account(
    acc: str,
    acc_dir: Path,
    chunk: list[dict],
    image_path: Path,
    default_caption: str,
    delay: float,
    headless: bool,
    channel: str,
    tabs_per_account: int,
) -> list[dict]:
    """يشغّل متصفح حساب واحد ويوزع حصته من الأرقام على عدة Tabs بالتوازي."""
    acc_dir.mkdir(parents=True, exist_ok=True)
    results = []

    with sync_playwright() as p:
        launch_kwargs = {
            "user_data_dir": str(acc_dir),
            "headless": headless,
            "args": ["--disable-blink-features=AutomationControlled"],
        }
        if channel:
            launch_kwargs["channel"] = channel

        context = p.chromium.launch_persistent_context(**launch_kwargs)
        main_page = context.pages[0] if context.pages else context.new_page()
        main_page.goto("https://web.whatsapp.com", wait_until="domcontentloaded")

        print(f"⏳ [{acc}] اعمل Scan للـ QR Code لو أول مرة (معاك 3 دقائق)...")
        try:
            _wait_until_wa_ready(main_page, timeout_ms=180_000)
            print(f"✅ [{acc}] جاهز! هيبدأ يبعت {len(chunk)} رقم على {tabs_per_account} Tabs.")
        except PlaywrightTimeoutError:
            print(f"⚠️ [{acc}] انتهى وقت تسجيل الدخول.")
            context.close()
            return [
                {
                    "Phone": item["Phone"],
                    "Account": acc,
                    "Status": "FAILED",
                    "Error": "QR login timeout",
                }
                for item in chunk
            ]

        # تجهيز Tabs إضافية لنفس الحساب
        pages = [main_page]
        for _ in range(max(1, tabs_per_account) - 1):
            extra_page = context.new_page()
            extra_page.goto("https://web.whatsapp.com", wait_until="domcontentloaded")
            pages.append(extra_page)

        def run_on_tab(tab_page, item):
            phone = item["Phone"]
            msg_caption = item.get("Message", "").strip() or default_caption
            try:
                _send_on_page(tab_page, phone, image_path, msg_caption, delay)
                print(f"✅ [{acc}] تم الإرسال إلى {phone}")
                return {"Phone": phone, "Account": acc, "Status": "SENT", "Error": ""}
            except Exception as e:
                print(f"❌ [{acc}] فشل الإرسال إلى {phone}: {e}")
                return {"Phone": phone, "Account": acc, "Status": "FAILED", "Error": str(e)}

        # توزيع حصة الحساب على الـ Tabs المتاحة بالتوازي
        with ThreadPoolExecutor(max_workers=len(pages)) as tab_pool:
            futures = []
            for idx, item in enumerate(chunk):
                assigned_page = pages[idx % len(pages)]
                futures.append(tab_pool.submit(run_on_tab, assigned_page, item))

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
        tabs_per_account: int = 2,
    ):
        self.accounts = accounts
        self.profiles_dir = Path(profiles_dir).resolve()
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        self.headless = headless
        self.channel = channel
        self.tabs_per_account = max(1, tabs_per_account)

    def send_campaign(
        self,
        contacts: list[dict],
        image_path: str | Path,
        caption: str = "",
        delay_between_messages: float = 1.5,
    ) -> list[dict]:
        img = Path(image_path).resolve()
        if not img.exists():
            raise FileNotFoundError(f"الصورة غير موجودة: {img}")

        if not self.accounts:
            raise RuntimeError("مفيش حسابات محددة للإرسال.")

        # تقسيم الأرقام بالتساوي على الحسابات
        chunks: list[list[dict]] = [[] for _ in self.accounts]
        for idx, item in enumerate(contacts):
            chunks[idx % len(self.accounts)].append(item)

        all_results: list[dict] = []

        with ThreadPoolExecutor(max_workers=len(self.accounts)) as acc_pool:
            future_to_acc = {}
            for acc, chunk in zip(self.accounts, chunks):
                if not chunk:
                    continue
                acc_dir = self.profiles_dir / acc
                fut = acc_pool.submit(
                    _worker_for_account,
                    acc,
                    acc_dir,
                    chunk,
                    img,
                    caption,
                    delay_between_messages,
                    self.headless,
                    self.channel,
                    self.tabs_per_account,
                )
                future_to_acc[fut] = acc

            for fut in as_completed(future_to_acc):
                all_results.extend(fut.result())

        return all_results
    
    