import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import defaultdict


class SessionManager:
    """会话管理器 - 负责对话历史的持久化存储"""

    def __init__(self, sessions_dir: str = "./data/sessions"):
        self.sessions_dir = sessions_dir
        os.makedirs(sessions_dir, exist_ok=True)

    def _get_session_file(self, session_id: str) -> str:
        """获取会话文件路径"""
        return os.path.join(self.sessions_dir, f"{session_id}.json")

    def save_session(self, session_id: str, messages: List[Dict], title: str = None):
        """保存会话"""
        if not title:
            # 自动生成标题：使用最后一条用户消息
            user_messages = [msg for msg in messages if msg["role"] == "user"]
            if user_messages:
                last_msg = user_messages[-1]["content"]
                title = last_msg[:30] + "..." if len(last_msg) > 30 else last_msg
            else:
                title = f"会话 {datetime.now().strftime('%Y-%m-%d %H:%M')}"

        # 检查是否已存在，保留置顶状态
        existing_session = self.load_session(session_id)
        is_pinned = existing_session.get("is_pinned", False) if existing_session else False

        session_data = {
            "session_id": session_id,
            "title": title,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "messages": messages,
            "is_pinned": is_pinned
        }

        file_path = self._get_session_file(session_id)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)

        return session_data

    def load_session(self, session_id: str) -> Optional[Dict]:
        """加载会话"""
        file_path = self._get_session_file(session_id)
        if not os.path.exists(file_path):
            return None

        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def list_sessions(self) -> List[Dict]:
        """列出所有会话"""
        sessions = []
        for filename in os.listdir(self.sessions_dir):
            if filename.endswith(".json"):
                session_id = filename[:-5]  # 去掉 .json 后缀
                session = self.load_session(session_id)
                if session:
                    sessions.append({
                        "session_id": session["session_id"],
                        "title": session["title"],
                        "created_at": session["created_at"],
                        "updated_at": session["updated_at"],
                        "message_count": len(session["messages"]),
                        "is_pinned": session.get("is_pinned", False)
                    })

        # 置顶的排在前面，然后按更新时间排序
        sessions.sort(key=lambda x: (not x["is_pinned"], x["updated_at"]), reverse=True)
        return sessions

    def list_sessions_grouped(self) -> Dict[str, List[Dict]]:
        """按时间分组列出会话"""
        sessions = self.list_sessions()
        now = datetime.now()
        today = now.date()
        yesterday = today - timedelta(days=1)

        grouped = defaultdict(list)

        for session in sessions:
            try:
                updated_date = datetime.fromisoformat(session["updated_at"]).date()
            except:
                updated_date = today

            # 置顶的放到最前面
            if session["is_pinned"]:
                grouped["📌 置顶"].append(session)
            elif updated_date == today:
                grouped["今天"].append(session)
            elif updated_date == yesterday:
                grouped["昨天"].append(session)
            elif (today - updated_date).days <= 7:
                grouped["最近7天"].append(session)
            elif updated_date.month == now.month and updated_date.year == now.year:
                grouped[f"{updated_date.year}-{updated_date.month:02d}"].append(session)
            else:
                grouped[f"{updated_date.year}-{updated_date.month:02d}"].append(session)

        return dict(grouped)

    def delete_session(self, session_id: str) -> bool:
        """删除会话"""
        file_path = self._get_session_file(session_id)
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False

    def rename_session(self, session_id: str, new_title: str) -> bool:
        """重命名会话"""
        session = self.load_session(session_id)
        if not session:
            return False

        session["title"] = new_title
        session["updated_at"] = datetime.now().isoformat()

        file_path = self._get_session_file(session_id)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(session, f, ensure_ascii=False, indent=2)

        return True

    def toggle_pin(self, session_id: str) -> bool:
        """切换置顶状态"""
        session = self.load_session(session_id)
        if not session:
            return False

        session["is_pinned"] = not session.get("is_pinned", False)
        session["updated_at"] = datetime.now().isoformat()

        file_path = self._get_session_file(session_id)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(session, f, ensure_ascii=False, indent=2)

        return session["is_pinned"]

    def generate_session_id(self) -> str:
        """生成新的会话ID"""
        return datetime.now().strftime("%Y%m%d_%H%M%S")


# 全局实例
session_manager = SessionManager()
