import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] - [%(levelname)s] - %(message)s",
    handlers=[
        logging.FileHandler("tournament_app.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)

def display_matches(match_list: list) -> None:
    logging.info("User viewed the match list.")
    
    if not match_list:
        print("\nHiện chưa có trận đấu nào trong hệ thống.")
        return

    print("\n--- LỊCH THI ĐẤU & KẾT QUẢ ---")
    print(f"{'Mã trận':<10} | {'Đội A':<15} | {'Đội B':<15} | {'Tỷ số':<7} | Trạng thái")
    print("-" * 70)
    
    for match in match_list:
        try:
            match_id = match.get("match_id", "N/A")
            team_a = match.get("team_a", "N/A")
            team_b = match.get("team_b", "N/A")
            score_a = match.get("score_a", 0)
            score_b = match.get("score_b", 0)
            status = match.get("status", "Unknown")
            
            print(f"{match_id:<10} | {team_a:<15} | {team_b:<15} | {score_a}-{score_b:<5} | {status}")
        except KeyError as e:
            logging.error(f"Missing expected key in match record. Error: {str(e)}")
            print(f"[Lỗi dữ liệu] Trận đấu thiếu trường thông tin: {str(e)}")

def add_match(match_list: list) -> None:
    print("\n--- THÊM TRẬN ĐẤU MỚI ---")
    match_id = input("Nhập mã trận đấu: ").strip()
    
    if not match_id:
        print("\nMã trận đấu không được để trống.")
        logging.warning("User tried to add a match with empty match ID.")
        return

    for match in match_list:
        if match.get("match_id") == match_id:
            print(f"\nLỗi: Mã trận đấu {match_id} đã tồn tại.")
            logging.warning(f"Match ID {match_id} already exists.")
            return

    team_a = input("Nhập tên Đội A: ").strip()
    if not team_a:
        print("\nTên đội không được để trống.")
        logging.warning("User tried to add a match with empty team name.")
        return

    team_b = input("Nhập tên Đội B: ").strip()
    if not team_b:
        print("\nTên đội không được để trống.")
        logging.warning("User tried to add a match with empty team name.")
        return

    new_match = {
        "match_id": match_id,
        "team_a": team_a,
        "team_b": team_b,
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
    match_list.append(new_match)
    print(f"\nThành công: Đã thêm trận đấu {match_id}.")
    logging.info(f"Match {match_id} added successfully")

def get_valid_score(team_label: str) -> int:
    while True:
        try:
            score_input = input(f"Nhập điểm {team_label}: ").strip()
            score = int(score_input)
            if score < 0:
                print("\nĐiểm số phải lớn hơn hoặc bằng 0.")
                logging.error(f"Negative score input detected: {score}")
                continue
            return score
        except ValueError as e:
            print("\nĐiểm số phải là số nguyên. Vui lòng nhập lại.")
            logging.error(f"Invalid score input. Error: {str(e)}")

def update_score(match_list: list) -> None:
    print("\n--- CẬP NHẬT TỶ SỐ TRẬN ĐẤU ---")
    target_id = input("Nhập mã trận đấu cần cập nhật: ").strip()
    
    target_match = None
    for match in match_list:
        if match.get("match_id") == target_id:
            target_match = match
            break
            
    if not target_match:
        print(f"\nKhông tìm thấy trận đấu mang mã {target_id}.")
        logging.warning(f"User tried to update non-existing match {target_id}")
        return

    print(f"\nTrận đấu: {target_match['team_a']} vs {target_match['team_b']} ({target_match['status']})")
    
    score_a = get_valid_score(f"Đội A ({target_match['team_a']})")
    score_b = get_valid_score(f"Đội B ({target_match['team_b']})")
    
    is_completed = True
    if score_a == 0 and score_b == 0:
        while True:
            confirm = input("Tỷ số đang là 0-0. Trọng tài có xác nhận trận đã hoàn thành không? (y/n): ").strip().lower()
            if confirm == 'y':
                is_completed = True
                break
            elif confirm == 'n':
                is_completed = False
                break
            else:
                print("Vui lòng chỉ nhập 'y' hoặc 'n'.")
                
    target_match["score_a"] = score_a
    target_match["score_b"] = score_b
    target_match["status"] = "Completed" if is_completed else "Pending"
    
    print(f"\nThành công: Đã cập nhật tỷ số trận đấu {target_id}.")
    logging.info(f"Match {target_id} score updated successfully")

def determine_winner(match: dict) -> str:
    if match.get("status") == "Pending":
        return "Not Started"
        
    try:
        score_a = match["score_a"]
        score_b = match["score_b"]
        
        if score_a > score_b:
            return match["team_a"]
        elif score_b > score_a:
            return match["team_b"]
        else:
            return "Draw"
    except KeyError as e:
        logging.error(f"KeyError inside determine_winner: {str(e)}")
        return "Error: Missing Data"

def generate_report(match_list: list) -> None:
    print("\n--- BÁO CÁO THỐNG KÊ GIẢI ĐẤU ---")
    completed_count = 0
    
    for match in match_list:
        if match.get("status") == "Completed":
            winner = determine_winner(match)
            print(f"{match['match_id']}: {match['team_a']} {match['score_a']}-{match['score_b']} {match['team_b']} | Kết quả: {winner}")
            completed_count += 1
            
    if completed_count == 0:
        print("Chưa có trận đấu nào hoàn thành.")
        
    print(f"\nTổng số trận đã hoàn thành: {completed_count}")
    logging.info("User generated tournament report.")

def main():
    matches = [
        {
            "match_id": "M01",
            "team_a": "T1",
            "team_b": "GenG",
            "score_a": 2,
            "score_b": 1,
            "status": "Completed"
        },
        {
            "match_id": "M02",
            "team_a": "JDG",
            "team_b": "BLG",
            "score_a": 0,
            "score_b": 0,
            "status": "Pending"
        }
    ]

    while True:
        print("\n===== HỆ THỐNG QUẢN LÝ GIẢI ĐẤU RIKKEI ESPORTS =====")
        print("1. Hiển thị lịch thi đấu & Kết quả")
        print("2. Thêm trận đấu mới")
        print("3. Cập nhật tỷ số trận đấu")
        print("4. Báo cáo thống kê")
        print("5. Thoát chương trình")
        print("==================================================")
        
        choice = input("Chọn chức năng (1-5): ").strip()
        
        if choice == "1":
            display_matches(matches)
        elif choice == "2":
            add_match(matches)
        elif choice == "3":
            update_score(matches)
        elif choice == "4":
            generate_report(matches)
        elif choice == "5":
            print("\nĐang đóng hệ thống giải đấu. Tạm biệt!")
            logging.info("System closed and exited by user.")
            break
        else:
            print("\nLựa chọn không hợp lệ! Vui lòng nhập lại từ 1 đến 5.")
            logging.warning("Invalid menu choice selected.")

if __name__ == "__main__":
    main()