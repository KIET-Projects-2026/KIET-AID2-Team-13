import tkinter as tk
from home import HomePage
from analytics import AnalyticsPage
from feedback import FeedbackPage
from visualization import VisualizationPage


class PeopleTrackerApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # ---------------- APP CONFIG ----------------
        self.title("People Tracker Dashboard")
        self.geometry("1100x750")
        self.configure(bg="#f5f5f5")

        # ---------------- GLOBAL STATE ----------------
        self.people_counts = []     # live people count list
        self.crowd_levels = []      # optional (future use)
        self.video_id = 0           # 🔥 CRITICAL: identifies each new video/webcam session

        # ---------------- PAGE CONTAINER ----------------
        container = tk.Frame(self, bg="#f5f5f5")
        container.pack(expand=True, fill="both")

        # ---------------- PAGES ----------------
        self.pages = {}

        self.pages["HomePage"] = HomePage(container, self)
        self.pages["VisualizationPage"] = VisualizationPage(container, self)
        self.pages["AnalyticsPage"] = AnalyticsPage(container, self)
        self.pages["FeedbackPage"] = FeedbackPage(container, self)

        for page in self.pages.values():
            page.place(x=0, y=0, relwidth=1, relheight=1)

        # ---------------- DEFAULT PAGE ----------------
        self.show_page("HomePage")

    # ---------------- PAGE SWITCHING ----------------
    def show_page(self, page_name):
        page = self.pages.get(page_name)
        if page is None:
            return

        # Stop analytics updates when leaving page
        for p in self.pages.values():
            if hasattr(p, "stop_live_updates"):
                p.stop_live_updates()

        # Start analytics updates only when analytics page is active
        if page_name == "AnalyticsPage":
            page.start_live_updates()

        page.tkraise()

    # ---------------- VIDEO CONTROL HELPERS ----------------
    def start_new_video(self):
        """
        Call this when:
        - a new video is uploaded
        - webcam is started
        """
        self.video_id += 1               # 🔥 NEW SESSION
        self.people_counts.clear()       # reset analytics data

    def stop_video(self):
        """
        Call this when:
        - video ends
        - stop button is clicked
        """
        self.people_counts.clear()


if __name__ == "__main__":
    app = PeopleTrackerApp()
    app.mainloop()
