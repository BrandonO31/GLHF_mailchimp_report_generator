import os
import datetime
import pytz
from dotenv import load_dotenv
from collections import Counter
from mailchimp_marketing import Client
from mailchimp_marketing.api_client import ApiClientError
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


# ─── 1. CONFIG ────────────────────────────────────────────────────
load_dotenv()
API_KEY = os.getenv("MAILCHIMP_API_KEY")
SERVER_PREFIX = os.getenv("MAILCHIMP_SERVER_PREFIX")  # e.g. "us8"
PSP = os.getenv("MAILCHIMP_PSP_ID")
CJ = os.getenv("MAILCHIMP_CJ_ID")
SN = os.getenv("MAILCHIMP_50SN_ID")
GHLF = os.getenv("MAILCHIMP_GHLF_ID")
AP = os.getenv("MAILCHIMP_AP_ID")

client = Client()
client.set_config({
    "api_key": API_KEY,
    "server": SERVER_PREFIX
})

# Date range configuration
LOOKBACK_YEARS = 0  # Adjust as needed
LOOKBACK_MONTHS = 8  # Adjust as needed

# List filtering (set to None to include all lists)
#TARGET_LIST_IDS = None  # Can be None or a list of list IDs to filter
#TARGET_LIST_IDS = [PSP,CJ,SN,GHLF,AP] #Full list of IDs to filter
TARGET_LIST_IDS = [SN] #CHANGE THIS TO YOUR LISTS

# ─── 2. HELPERS ────────────────────────────────────────────────────
def to_dt(ts_iso: str) -> datetime.datetime:
    """Parse an ISO-8601 timestamp and convert to US Eastern Time."""
    if not ts_iso or not ts_iso.strip():
        raise ValueError("Empty timestamp")
    
    # Convert Z to +00:00 for UTC
    if ts_iso.endswith("Z"):
        ts_iso = ts_iso.replace("Z", "+00:00")
    
    # Parse the timestamp into datetime
    dt_utc = datetime.datetime.fromisoformat(ts_iso)
    
    # Make sure it's UTC aware if no timezone specified
    if dt_utc.tzinfo is None:
        dt_utc = dt_utc.replace(tzinfo=datetime.timezone.utc)
    
    # Convert to US Eastern Time
    eastern = pytz.timezone('America/New_York')
    dt_est = dt_utc.astimezone(eastern)
    
    return dt_est

def get_adjusted_opens(report: dict) -> tuple[int, int]:
    """
    Gets both raw and proxy-excluded (Apple MPP adjusted) opens.
    Returns tuple of (adjusted_opens, total_opens)
    """
    opens = report.get("opens", {})
    total_opens = opens.get("unique_opens", 0)
    adjusted_opens = opens.get("proxy_excluded_unique_opens", 0)
    
    return adjusted_opens, total_opens

def fetch_all_sent_campaigns() -> list:
    """Retrieve campaigns with status 'sent' from the lookback period."""
    campaigns = []
    count, offset = 100, 0
    
    now = datetime.datetime.now(pytz.timezone('America/New_York'))
    cutoff = now - datetime.timedelta(days=365*LOOKBACK_YEARS + 30*LOOKBACK_MONTHS)
    
    while True:
        resp = client.campaigns.list(
            count=count,
            offset=offset,
            status='sent',
            since_send_time=cutoff.isoformat()
        )
        
        batch = resp.get("campaigns", [])
        if not batch:
            break
        
        
        # Filter by list ID if specified
        if TARGET_LIST_IDS is not None:
            batch = [
                c for c in batch 
                if c.get("recipients", {}).get("list_id") in TARGET_LIST_IDS
            ]
        
        campaigns.extend(batch)
        
        if len(batch) < count:
            break
        offset += count
    
    return campaigns

# ─── 3. INITIALIZE ACCUMULATORS ────────────────────────────────────
opens_by_wd = Counter()      # weekday → sum of adjusted opens
raw_opens_by_wd = Counter()  # weekday → sum of raw opens
clicks_by_wd = Counter()     # weekday → sum of unique clicks
delivered_by_wd = Counter()  # weekday → sum of delivered emails

opens_by_hr = Counter()      # hour → sum of adjusted opens
raw_opens_by_hr = Counter()  # hour → sum of raw opens
clicks_by_hr = Counter()     # hour → sum of unique clicks
delivered_by_hr = Counter()  # hour → sum of delivered emails

# ─── 4. PROCESS CAMPAIGNS ───────────────────────────────────────────
campaigns = []
try:
    campaigns = fetch_all_sent_campaigns()
    for camp in campaigns:
        cid = camp["id"]
        rpt = client.reports.get_campaign_report(cid)

        send_time = rpt.get("send_time")
        if not send_time:
            continue

        # Get delivered emails directly from report
        delivered = rpt.get("delivery_status", {}).get("emails_sent", 0)

        # Parse send_time into datetime
        try:
            dt_send = to_dt(send_time)
        except ValueError:
            continue

        wd = dt_send.weekday()  # 0=Mon ... 6=Sun
        hr = dt_send.hour       # 0-23

        # Get both adjusted and raw opens
        adjusted_opens, total_opens = get_adjusted_opens(rpt)
        unique_clicks = rpt.get("clicks", {}).get("unique_clicks", 0)
        
        # Print debug info
        print(f"Campaign {cid}: {total_opens} raw opens -> {adjusted_opens} adjusted opens"
              f" ({unique_clicks} clicks / {delivered} delivered)")

        # Accumulate into weekday buckets
        opens_by_wd[wd] += adjusted_opens
        raw_opens_by_wd[wd] += total_opens
        clicks_by_wd[wd] += unique_clicks
        delivered_by_wd[wd] += delivered

        # Accumulate into hour buckets
        opens_by_hr[hr] += adjusted_opens
        raw_opens_by_hr[hr] += total_opens
        clicks_by_hr[hr] += unique_clicks
        delivered_by_hr[hr] += delivered

except ApiClientError as e:
    print(f"Mailchimp API error: {e.text}")
    raise

# ─── 5. COMPUTE RATES ──────────────────────────────────────────────
def weekday_name(day: int) -> str:
    return ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][day]

print("\n=== Campaign Performance Analysis ===")
print(f"\nAnalyzed {len(campaigns)} campaigns from the past {LOOKBACK_YEARS} years"
      f" and {LOOKBACK_MONTHS} months")

print("\n=== By Weekday ===")
for day in range(7):
    delivered = delivered_by_wd[day]
    if not delivered:
        continue
        
    adjusted_opens = opens_by_wd[day]
    raw_opens = raw_opens_by_wd[day]
    clicks = clicks_by_wd[day]
    
    print(f"\n{weekday_name(day)}:")
    print(f"  Delivered: {delivered:,}")
    print(f"  Raw Opens: {raw_opens:,} ({raw_opens/delivered:.2%})")
    print(f"  Adjusted Opens: {adjusted_opens:,} ({adjusted_opens/delivered:.2%})")
    print(f"  Clicks: {clicks:,} ({clicks/delivered:.2%})")
    if adjusted_opens:
        print(f"  Click-to-Open Rate: {clicks/adjusted_opens:.2%}")

print("\n=== By Hour (EST) ===")
for hr in range(24):
    delivered = delivered_by_hr[hr]
    if not delivered:
        continue
        
    adjusted_opens = opens_by_hr[hr]
    raw_opens = raw_opens_by_hr[hr]
    clicks = clicks_by_hr[hr]
    
    print(f"\n{hr:02d}:00 EST:")
    print(f"  Delivered: {delivered:,}")
    print(f"  Raw Opens: {raw_opens:,} ({raw_opens/delivered:.2%})")
    print(f"  Adjusted Opens: {adjusted_opens:,} ({adjusted_opens/delivered:.2%})")
    print(f"  Clicks: {clicks:,} ({clicks/delivered:.2%})")
    if adjusted_opens:
        print(f"  Click-to-Open Rate: {clicks/adjusted_opens:.2%}")

print("\n=== Overall Summary ===")
total_delivered = sum(delivered_by_wd.values())
total_raw_opens = sum(raw_opens_by_wd.values())
total_adjusted_opens = sum(opens_by_wd.values())
total_clicks = sum(clicks_by_wd.values())

print(f"Total Emails Delivered: {total_delivered:,}")
print(f"Raw Opens: {total_raw_opens:,} ({total_raw_opens/total_delivered:.2%})")
print(f"Adjusted Opens: {total_adjusted_opens:,} ({total_adjusted_opens/total_delivered:.2%})")
print(f"Total Clicks: {total_clicks:,} ({total_clicks/total_delivered:.2%})")
if total_adjusted_opens:
    print(f"Overall Click-to-Open Rate: {total_clicks/total_adjusted_opens:.2%}")

# ─── 6. BUILD DATAFRAMES ────────────────────────────────────────────
MIN_DELIVERED = 1000  # Minimum emails delivered to include in analysis

# Create weekday dataframe with numerical index first
df_wd = pd.DataFrame({
    "delivered": [delivered_by_wd[d] for d in range(7)],
    "adjusted_opens": [opens_by_wd[d] for d in range(7)],
    "raw_opens": [raw_opens_by_wd[d] for d in range(7)],
    "clicks": [clicks_by_wd[d] for d in range(7)],
}, index=range(7))

# Add weekday names after creating rates
df_wd.index = [weekday_name(d) for d in range(7)]

# Create hourly dataframe (this was working correctly)
df_hr = pd.DataFrame({
    "delivered": [delivered_by_hr[h] for h in range(24)],
    "adjusted_opens": [opens_by_hr[h] for h in range(24)],
    "raw_opens": [raw_opens_by_hr[h] for h in range(24)],
    "clicks": [clicks_by_hr[h] for h in range(24)],
}, index=range(24))

# Calculate rates and filter by minimum delivered
for df in [df_wd, df_hr]:
    # Calculate rates first
    df["adjusted_open_rate"] = df["adjusted_opens"] / df["delivered"]
    df["raw_open_rate"] = df["raw_opens"] / df["delivered"]
    df["click_rate"] = df["clicks"] / df["delivered"]
    df["click_to_open_rate"] = df["clicks"] / df["adjusted_opens"]
    
    # Then filter out low-volume periods
    df["valid_sample"] = df["delivered"] >= MIN_DELIVERED
    
    # Replace rates where sample size is too small with NaN
    rate_columns = [col for col in df.columns if col.endswith("_rate")]
    for col in rate_columns:
        df.loc[~df["valid_sample"], col] = np.nan

# ─── 7. PLOT ────────────────────────────────────────────────────────
plt.style.use('bmh')  # Use a built-in style that works well for data visualization

def create_performance_plot(df, title, is_hourly=False):
    """Create a two-panel plot with rates and volume."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    fig.suptitle(title, fontsize=12, y=1.02)
    
    # Plot rates
    if is_hourly:
        df[["adjusted_open_rate", "click_rate"]].plot(
            marker="o",
            ax=ax1,
            linewidth=2
        )
    else:
        df[["adjusted_open_rate", "click_rate"]].plot(
            kind="bar",
            ax=ax1,
            width=0.8
        )
    
    ax1.set_ylabel("Rate")
    ax1.set_title(f"Engagement Rates (min {MIN_DELIVERED:,} delivered)")
    ax1.legend(["Adjusted Open Rate", "Click Rate"])
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(bottom=0)
    
    # Format rate labels as percentages
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: '{:.1%}'.format(y)))
    
    # Plot volume
    df["delivered"].plot(
        kind="bar",
        ax=ax2,
        color="gray",
        alpha=0.3,
        width=0.8
    )
    ax2.set_ylabel("Emails Delivered")
    ax2.grid(True, alpha=0.3)
    ax2.axhline(y=MIN_DELIVERED, color='r', linestyle='--', alpha=0.5, 
                label=f'Min Sample Size ({MIN_DELIVERED:,})')
    ax2.legend()
    
    # Format volume labels with thousands separator
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: format(int(x), ',')))
    
    if is_hourly:
        ax2.set_xlabel("Hour (EST)")
    
    plt.tight_layout()
    return fig

# Create and save plots
weekday_fig = create_performance_plot(
    df_wd, 
    "Email Performance by Weekday",
    is_hourly=False
)
weekday_fig.savefig('weekday_performance.png', dpi=300, bbox_inches='tight')

hourly_fig = create_performance_plot(
    df_hr, 
    "Email Performance by Hour",
    is_hourly=True
)
hourly_fig.savefig('hourly_performance.png', dpi=300, bbox_inches='tight')

plt.show()

# Print statistical summary
print("\n=== Statistical Summary ===")
for period, df in [("Weekday", df_wd), ("Hourly", df_hr)]:
    print(f"\n{period} Performance (filtered for {MIN_DELIVERED:,}+ delivered):")
    valid_data = df[df["valid_sample"]]
    
    for col in ["adjusted_open_rate", "click_rate", "click_to_open_rate"]:
        stats = valid_data[col].describe()
        print(f"\n{col}:")
        print(f"  Mean: {stats['mean']:.2%}")
        print(f"  Median: {stats['50%']:.2%}")
        print(f"  Std Dev: {stats['std']:.2%}")
        print(f"  Min: {stats['min']:.2%}")
        print(f"  Max: {stats['max']:.2%}")