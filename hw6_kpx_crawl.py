# hw6.py
import os
import time
import traceback
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


CHROME_DRIVER_PATH = r"C:\Users\82109\Downloads\chromedriver-win64\chromedriver.exe"
DOWNLOAD_DIR = r"C:\Users\82109\kpx"
TARGET_DATE = "2017-12-20"
TIMEOUT = 18


os.makedirs(DOWNLOAD_DIR, exist_ok=True)
def log(msg):
    print(msg)

def js_click(driver, el):
    try:
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        driver.execute_script("arguments[0].click();", el)
        return True
    except Exception:
        return False

def is_sane_element(e):
    try:
        tag = e.tag_name.lower()
        size = e.size
        displayed = e.is_displayed()
        if tag in ("html", "body"):
            return False
        if not displayed:
            return False
        if size.get('width', 0) == 0 or size.get('height', 0) == 0:
            return False
        return True
    except Exception:
        return False

def find_and_click_candidates(driver, xpaths, description):
    for xp in xpaths:
        try:
            elems = driver.find_elements(By.XPATH, xp)
            log(f"[DEBUG] {description} candidates for xpath='{xp}': {len(elems)}")
            for e in elems:
                try:
                    if not is_sane_element(e):
                        continue
                    # try native click first
                    try:
                        e.click()
                        log(f"[OK] clicked {description} via element.click() (xpath: {xp})")
                        return True
                    except Exception:
                        # fallback to JS click
                        if js_click(driver, e):
                            log(f"[OK] clicked {description} via JS click (xpath: {xp})")
                            return True
                except Exception as ex:
                    log(f"[WARN] candidate inspect/click error: {ex}")
                    continue
        except Exception as ex:
            log(f"[WARN] find error for xpath {xp}: {ex}")
            continue
    return False

def wait_for_download(directory, timeout=30):
    end = time.time() + timeout
    while time.time() < end:
        for fn in os.listdir(directory):
            if fn.lower().endswith((".xls", ".xlsx")):
                return os.path.join(directory, fn)
        time.sleep(1)
    return None

options = webdriver.ChromeOptions()
prefs = {
    "download.default_directory": DOWNLOAD_DIR,
    "download.prompt_for_download": False,
    "safebrowsing.enabled": True
}
options.add_experimental_option("prefs", prefs)
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")

service = Service(CHROME_DRIVER_PATH)
driver = None

try:
    log("=== START Chrome WebDriver ===")
    driver = webdriver.Chrome(service=service, options=options)
    wait = WebDriverWait(driver, TIMEOUT)
    driver.maximize_window()

    url = "https://new.kpx.or.kr/main/"
    log(f"[STEP] navigate to {url}")
    driver.get(url)
    time.sleep(2)


    # 상단의 툴바에서 주요산업을 누른다.
    if not find_and_click_candidates(driver,
        ["//a[contains(normalize-space(string(.)),'주요사업')]",
         "//nav//a[contains(.,'주요사업')]",
         "//a[contains(@href,'menu.es') and contains(.,'주요')]"],
        "주요사업"):
        raise RuntimeError("주요사업 클릭 실패")
    time.sleep(1.0)

    # 2) '전력관련정보' 클릭
    if not find_and_click_candidates(driver,
        ["//a[contains(normalize-space(string(.)),'전력관련정보') and (name()='a' or name()='button')]",
         "//a[contains(.,'전력 관련 정보') or contains(.,'전력관련정보')]",
         "//nav//a[contains(.,'전력') and contains(.,'정보')]"],
        "전력관련정보"):
        # iframe 내부에 있을 수 있으므로 iframe 탐색 후 다시 시도
        frames = driver.find_elements(By.TAG_NAME, "iframe")
        log(f"[DEBUG] frames found: {len(frames)} - trying inside frames")
        clicked = False
        for idx, fr in enumerate(frames):
            try:
                driver.switch_to.default_content()
                driver.switch_to.frame(fr)
                if find_and_click_candidates(driver,
                                            ["//*[contains(normalize-space(string(.)),'전력관련정보')]",
                                             "//*[contains(.,'전력관련정보') and (name()='a' or name()='button')]"],
                                            f"전력관련정보 (iframe idx={idx})"):
                    clicked = True
                    driver.switch_to.default_content()
                    break
            except Exception as e:
                log(f"[IFRAME ERR] idx={idx} -> {e}")
                driver.switch_to.default_content()
                continue
        driver.switch_to.default_content()
        if not clicked:
            raise RuntimeError("전력관련정보 클릭 실패")
    time.sleep(1.5)

    # 계통 한계 가격(SMP)가 나오는데 이를 누른다.
    smp_href_candidates = [
        "/smp/main/main.do",
        "menu.es?mid=a10404080100",
        "smpInland.es"
    ]
    clicked = False
    # try href anchors first
    for s in smp_href_candidates:
        anchors = driver.find_elements(By.XPATH, f"//a[contains(@href,'{s}')]")
        if anchors:
            for a in anchors:
                try:
                    href = a.get_attribute('href')
                    if href:
                        log(f"[INFO] navigating to SMP href: {href}")
                        driver.get(href)
                        clicked = True
                        break
                except Exception:
                    continue
        if clicked:
            break

    if not clicked:
        # 텍스트 기반으로 클릭 시도
        if not find_and_click_candidates(driver,
            ["//*[contains(normalize-space(string(.)),'계통한계가격(SMP)') and (name()='a' or name()='button')]",
             "//*[contains(normalize-space(string(.)),'계통한계가격') and (name()='a' or name()='button')]",
             "//*[contains(.,'계통') and contains(.,'한계') and contains(.,'가격')]"],
            "계통한계가격(SMP)"):
            raise RuntimeError("계통한계가격(SMP) 클릭 실패")
    time.sleep(2.0)


    driver.switch_to.default_content()
    frames = driver.find_elements(By.TAG_NAME, "iframe")
    if frames:
        switched = False
        for idx, fr in enumerate(frames):
            try:
                driver.switch_to.frame(fr)
                log(f"[OK] switched to iframe idx={idx} after SMP")
                switched = True
                break
            except Exception:
                driver.switch_to.default_content()
        if not switched:
            log("[INFO] could not switch to any iframe; staying in default content")
    time.sleep(0.8)

    # 날짜를 2017년 12월 20일로 바꾼다.
    date_candidates = [
        "//input[@id='searchDate']",
        "//input[@id='startDate']",
        "//input[contains(@id,'date')]",
        "//input[contains(@placeholder,'년') or contains(@placeholder,'yyyy')]",
        "//input[@type='text' and contains(@class,'date')]",
        "//input"
    ]
    date_set = False
    for xp in date_candidates:
        try:
            els = driver.find_elements(By.XPATH, xp)
            for e in els:
                try:
                    if not is_sane_element(e):
                        continue
                    driver.execute_script("arguments[0].removeAttribute('readonly')", e)
                    driver.execute_script("arguments[0].scrollIntoView({block:'center'})", e)
                    # set value via JS to trigger front-end listeners
                    driver.execute_script("arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('input')); arguments[0].dispatchEvent(new Event('change'));", e, TARGET_DATE)
                    log(f"[OK] 날짜 입력 via xpath: {xp}")
                    date_set = True
                    break
                except Exception:
                    continue
            if date_set:
                break
        except Exception:
            continue
    if not date_set:
        log("[WARN] 날짜 입력 자동화 실패; 수동으로 확인 필요.")

    time.sleep(1.0)

    search_xpaths = [
        "//button[contains(normalize-space(string(.)),'조회') or contains(normalize-space(string(.)),'검색')]",
        "//a[contains(normalize-space(string(.)),'조회') or contains(normalize-space(string(.)),'검색')]",
        "//*[(@role='button') and (contains(.,'조회') or contains(.,'검색'))]"
    ]
    if not find_and_click_candidates(driver, search_xpaths, "검색/조회 버튼"):
        # fallback: 전체 텍스트 탐색 (더 위험)
        if click_visible_by_text := False:
            pass
        raise RuntimeError("검색 클릭 실패")
    time.sleep(1.5)

    # 금일 버튼 옆에 있는 엑셀 다운로드를 누른다.
    downloaded = False

    download_id_candidates = ["excelDown", "btnExcel", "downloadExcel", "excel_download", "btn_download"]
    for did in download_id_candidates:
        try:
            el = driver.find_element(By.ID, did)
            if is_sane_element(el):
                js_click(driver, el)
                log(f"[OK] 엑셀 다운로드 클릭 via id: {did}")
                downloaded = True
                break
        except Exception:
            continue

    if not downloaded:
        download_xpaths = [
            "//button[contains(normalize-space(string(.)),'엑셀') or contains(normalize-space(string(.)),'Excel') or contains(normalize-space(string(.)),'다운로드') or contains(normalize-space(string(.)),'내보내')]",
            "//a[contains(normalize-space(string(.)),'엑셀') or contains(normalize-space(string(.)),'Excel') or contains(normalize-space(string(.)),'다운로드') or contains(normalize-space(string(.)),'내보내')]",
            "//*[contains(@title,'엑셀') or contains(@aria-label,'엑셀') or contains(@class,'excel') or contains(@class,'download')]"
        ]
        if find_and_click_candidates(driver, download_xpaths, "엑셀 다운로드 버튼"):
            downloaded = True

    if not downloaded:
        log("[WARN] 엑셀 다운로드 버튼을 찾지 못했습니다.")
    else:
        saved = wait_for_download(DOWNLOAD_DIR, timeout=30)
        if saved:
            log(f"[SUCCESS] 엑셀 다운로드 완료: {saved}")
        else:
            log("[WARN] 다운로드된 엑셀 파일을 찾지 못했습니다 (타임아웃).")

except Exception as ex:
    log("[FATAL] 예외 발생: " + str(ex))
    traceback.print_exc()
finally:
    if driver:
        driver.quit()

