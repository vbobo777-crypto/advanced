# kpx_smp_downloader.py
import os
import time
import traceback
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ==============================================================================
# 설정 (Configuration)
# ==============================================================================
# 1. 크롬 드라이버 실행 파일 경로
CHROME_DRIVER_PATH = r"C:\Users\82109\Downloads\chromedriver-win64\chromedriver.exe"

# 2. 파일 다운로드 경로
DOWNLOAD_DIR = r"C:\Users\82109\kpx"

# 3. 조회할 날짜
TARGET_DATE = "2017-12-20"

# --- 고급 설정 ---
LOG_DIR = os.path.join(DOWNLOAD_DIR, "logs")
TIMEOUT = 20  # 기본 대기 시간 (초)
SCREENSHOT_ON_ERROR = True


# ==============================================================================
# 헬퍼 함수 (Helper Functions)
# ==============================================================================
def log(message: str):
    """스크립트 진행 상황을 타임스탬프와 함께 출력합니다."""
    print(f"[{time.strftime('%H:%M:%S')}] {message}")


def save_screenshot(driver: webdriver.Chrome, name: str):
    """에러 발생 시 현재 화면을 캡처하여 로그 폴더에 저장합니다."""
    if not SCREENSHOT_ON_ERROR:
        return
    path = os.path.join(LOG_DIR, name)
    try:
        driver.save_screenshot(path)
        log(f"📸 스크린샷 저장: {path}")
    except Exception as e:
        log(f"❌ 스크린샷 저장 실패: {e}")


def _js_click(driver: webdriver.Chrome, element: WebElement):
    """JavaScript를 이용해 강제로 클릭을 실행합니다."""
    try:
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)
        driver.execute_script("arguments[0].click();", element)
        return True
    except Exception:
        return False


def find_and_click(driver: webdriver.Chrome, xpath_list: list, description: str, timeout: int = TIMEOUT) -> bool:
    """
    주어진 XPath 목록을 순서대로 시도하여, 가장 먼저 찾아지는 요소를 클릭합니다.
    일반 클릭 실패 시 JS 클릭을 자동으로 시도합니다.
    """
    for i, xpath in enumerate(xpath_list):
        try:
            # WebDriverWait를 사용해 요소가 클릭 가능해질 때까지 기다림
            element = WebDriverWait(driver, timeout if i == 0 else 3).until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
            try:
                element.click()
            except Exception:
                _js_click(driver, element)  # 일반 클릭 실패 시 JS 클릭으로 재시도

            log(f"✅ '{description}' 클릭 성공")
            return True
        except Exception:
            continue  # 다음 XPath 후보로 계속 진행

    log(f"❌ '{description}' 클릭 실패. 모든 후보를 찾지 못했습니다.")
    return False


def wait_for_download(directory: str, timeout: int = 30) -> str | None:
    """지정된 시간 동안 폴더를 감시하여 엑셀 파일 다운로드를 확인합니다."""
    log(f"파일 다운로드를 대기합니다... (최대 {timeout}초)")
    end_time = time.time() + timeout
    while time.time() < end_time:
        for filename in os.listdir(directory):
            if filename.lower().endswith((".xls", ".xlsx")) and not filename.startswith('~'):
                log(f"✅ 다운로드 성공: '{filename}'")
                return os.path.join(directory, filename)
        time.sleep(1)
    return None


# ==============================================================================
# 메인 스크립트 (Main Script)
# ==============================================================================
def main():
    # 폴더 준비
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)

    # 웹 드라이버 설정
    options = webdriver.ChromeOptions()
    prefs = {
        "download.default_directory": DOWNLOAD_DIR,
        "download.prompt_for_download": False,
        "safebrowsing.enabled": True
    }
    options.add_experimental_option("prefs", prefs)
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--start-maximized")

    driver = None
    try:
        log("🚀 WebDriver를 시작합니다...")
        service = Service(CHROME_DRIVER_PATH)
        driver = webdriver.Chrome(service=service, options=options)

        log(f"KPX 홈페이지로 이동합니다...")
        driver.get("https://new.kpx.or.kr/main/")
        time.sleep(3)  # 페이지의 동적 요소들이 로드될 시간을 줍니다.

        # KPX 사이트는 예측 불가능한 팝업이 많으므로, 모든 상호작용 전에 팝업을 먼저 정리합니다.
        log("팝업창 및 배너를 확인하고 닫습니다...")
        popup_xpaths = [
            "//div[@id='pop_survey']//a[contains(@class, 'close')]",  # 만족도 조사 팝업
            "//div[contains(@class, 'main-popup-con')]//button[contains(text(), '닫기')]",  # 대형 배너
            "//div[contains(@id, 'popup_')]//button[contains(., '닫기')]"  # 작은 공지들
        ]
        for xpath in popup_xpaths:
            try:
                elements = WebDriverWait(driver, 3).until(EC.presence_of_all_elements_located((By.XPATH, xpath)))
                for el in elements:
                    if el.is_displayed():
                        _js_click(driver, el)
                        log("팝업/배너 닫기 완료.")
                        time.sleep(0.5)
            except TimeoutException:
                pass  # 해당 종류의 팝업이 없으면 조용히 넘어감

        # --- 메뉴 네비게이션 ---
        if not find_and_click(driver, ["//div[@id='header']//a[contains(text(), '주요사업')]"], "주요사업 메뉴"):
            raise RuntimeError("메뉴 탐색 실패: '주요사업'")
        time.sleep(1)

        if not find_and_click(driver, ["//div[@class='nav_con']//a[contains(text(), '전력정보')]"], "전력정보 하위메뉴"):
            raise RuntimeError("메뉴 탐색 실패: '전력정보'")
        time.sleep(2)

        if not find_and_click(driver, ["//div[@class='lnb']//a[contains(text(), '계통 한계 가격(SMP)')]"], "SMP 페이지"):
            raise RuntimeError("메뉴 탐색 실패: '계통 한계 가격(SMP)'")
        time.sleep(2)

        # --- 데이터 조회 및 다운로드 ---
        log("데이터 조회 영역(iframe)으로 전환합니다.")
        WebDriverWait(driver, TIMEOUT).until(EC.frame_to_be_available_and_switch_to_it((By.ID, "ifrm")))

        log(f"날짜를 '{TARGET_DATE}'로 설정합니다.")
        date_input = WebDriverWait(driver, TIMEOUT).until(EC.element_to_be_clickable((By.NAME, "searchDate")))
        date_input.click()
        date_input.clear()
        time.sleep(0.5)
        date_input.send_keys(TARGET_DATE)

        if not find_and_click(driver, ["//button[contains(text(), '조회')]"], "'조회' 버튼"):
            raise RuntimeError("데이터 조회 실패: '조회' 버튼")
        time.sleep(3)

        log("엑셀 파일 다운로드를 시작합니다...")
        initial_files = set(os.listdir(DOWNLOAD_DIR))
        if not find_and_click(driver, ["//button[contains(text(), '엑셀다운로드')]"], "'엑셀다운로드' 버튼"):
            raise RuntimeError("다운로드 실패: '엑셀다운로드' 버튼")

        downloaded_file = wait_for_download(DOWNLOAD_DIR)
        if not downloaded_file:
            raise RuntimeError("파일 다운로드 실패: 지정된 시간 내에 파일을 찾지 못했습니다.")

        log(f"🎉 모든 작업 완료! 파일 경로: {downloaded_file}")

    except Exception as e:
        log(f"❌ 스크립트 실행 중 심각한 오류 발생: {e}")
        traceback.print_exc()
        if driver:
            save_screenshot(driver, "fatal_error.png")
    finally:
        if driver:
            driver.quit()
        log("👋 WebDriver를 종료합니다.")


if __name__ == "__main__":
    main()