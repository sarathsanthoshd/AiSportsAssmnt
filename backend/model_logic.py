import torch
import av
import numpy as np
from transformers import AutoProcessor, TimesformerForVideoClassification
import mediapipe as mp
from scipy.signal import find_peaks
import os

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5)

# Load Timesformer Model (do this once)
model_name = "facebook/timesformer-base-finetuned-k600"
processor = AutoProcessor.from_pretrained(model_name)
model = TimesformerForVideoClassification.from_pretrained(model_name)

# --------------------------
# Utility Functions (same as yours, slightly refactored)
# --------------------------
def load_video(path, num_frames=8):
    container = av.open(path)
    frames = []
    for frame in container.decode(video=0):
        if len(frames) < num_frames:
            frames.append(frame.to_ndarray(format="rgb24"))
        else:
            break
    return np.stack(frames) if frames else None

def classify_action(video_path):
    video = load_video(video_path, num_frames=8)
    if video is None:
        return "Unknown"
    inputs = processor(list(video), return_tensors="pt")
    with torch.no_grad():
        outputs = model(**inputs)
        predicted_class = outputs.logits.argmax(-1).item()
    return model.config.id2label[predicted_class]

def extract_keypoints_from_video(video_path, max_frames=150):
    container = av.open(video_path)
    frames, keypoints_list = [], []
    for i, frame in enumerate(container.decode(video=0)):
        if i >= max_frames:
            break
        img = frame.to_ndarray(format="rgb24")
        results = pose.process(img)
        if results.pose_landmarks:
            lm = np.array([[lm.x * img.shape[1], lm.y * img.shape[0]]
                           for lm in results.pose_landmarks.landmark])
            keypoints_list.append(lm)
        else:
            keypoints_list.append(None)
        frames.append(img)
    return keypoints_list, frames

def pose_coverage_ratio(keypoints_list):
    return sum(1 for kp in keypoints_list if kp is not None) / len(keypoints_list)

def compute_speeds(positions):
    positions = np.array([p for p in positions if not np.any(np.isnan(p))])
    if len(positions) < 2:
        return np.array([])
    diffs = np.diff(positions, axis=0)
    return np.linalg.norm(diffs, axis=1)

def wrist_positions_pixels_all(keypoints_list, frames):
    lw, rw = [], []
    for lm, f in zip(keypoints_list, frames):
        if lm is None:
            lw.append([np.nan, np.nan])
            rw.append([np.nan, np.nan])
        else:
            lw.append(lm[mp_pose.PoseLandmark.LEFT_WRIST.value][:2])
            rw.append(lm[mp_pose.PoseLandmark.RIGHT_WRIST.value][:2])
    return np.array(lw), np.array(rw)

# --------------------------
# Sport-specific Metrics (same logic, return dict)
# --------------------------
def assess_javelin_metrics(keypoints_list, frames):
    coverage = pose_coverage_ratio(keypoints_list)
    lw, rw = wrist_positions_pixels_all(keypoints_list, frames)
    lw_s, rw_s = compute_speeds(lw), compute_speeds(rw)
    if len(lw_s) == 0 and len(rw_s) == 0:
        return {"pose_coverage_ratio": round(coverage, 3)}
    speeds = rw_s if np.nanmax(rw_s or [0]) >= np.nanmax(lw_s or [0]) else lw_s
    release_angle, max_speed = None, None
    if np.any(~np.isnan(speeds)):
        release_idx = int(np.nanargmax(speeds))
        max_speed = float(np.nanmax(speeds))
        lm = keypoints_list[release_idx]
        if lm is not None:
            sh = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value][:2]
            el = lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value][:2]
            wr = lm[mp_pose.PoseLandmark.RIGHT_WRIST.value][:2]
            v1, v2 = el - sh, wr - el
            cosang = np.dot(v1, v2) / (np.linalg.norm(v1)*np.linalg.norm(v2) + 1e-8)
            release_angle = float(np.degrees(np.arccos(np.clip(cosang, -1, 1))))
    return {
        "pose_coverage_ratio": round(coverage, 3),
        "release_angle_deg": release_angle,
        "max_wrist_speed_px_per_frame": max_speed,
    }

def assess_table_tennis_metrics(keypoints_list, frames):
    coverage = pose_coverage_ratio(keypoints_list)
    lw, rw = wrist_positions_pixels_all(keypoints_list, frames)
    lw_s, rw_s = compute_speeds(lw), compute_speeds(rw)
    combined_s = np.concatenate([lw_s, rw_s])
    if len(combined_s) == 0:
        return {"pose_coverage_ratio": round(coverage, 3)}
    mean_s, std_s = np.nanmean(combined_s), np.nanstd(combined_s)
    threshold = mean_s + 0.7 * std_s if std_s > 0 else mean_s + 1e-6
    peaks, _ = find_peaks(combined_s, height=threshold, distance=2)
    return {
        "pose_coverage_ratio": round(coverage, 3),
        "rally_count": int(len(peaks)),
        "avg_wrist_speed_px": float(np.nanmean(combined_s)),
        "peak_wrist_speed_px": float(np.nanmax(combined_s)),
    }

def assess_archery_metrics(keypoints_list, frames):
    coverage = pose_coverage_ratio(keypoints_list)
    draw_lengths, shoulder_widths = [], []
    for lm, f in zip(keypoints_list, frames):
        if lm is None:
            draw_lengths.append(np.nan); shoulder_widths.append(np.nan)
        else:
            lsh = lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value][:2]
            rsh = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value][:2]
            lw = lm[mp_pose.PoseLandmark.LEFT_WRIST.value][:2]
            rw = lm[mp_pose.PoseLandmark.RIGHT_WRIST.value][:2]
            mid = (lsh + rsh) / 2
            draw_lengths.append(max(np.linalg.norm(lw - mid), np.linalg.norm(rw - mid)))
            shoulder_widths.append(np.linalg.norm(lsh - rsh))
    draw_ratio = float(np.nanmax(draw_lengths) / (np.nanmedian(shoulder_widths) + 1e-8))
    return {
        "pose_coverage_ratio": round(coverage, 3),
        "max_draw_ratio": round(draw_ratio, 3),
    }

def assess_pushups_metrics(keypoints_list, frames):
    coverage = pose_coverage_ratio(keypoints_list)
    hip_y = [lm[mp_pose.PoseLandmark.LEFT_HIP.value][1] if lm is not None else np.nan for lm in keypoints_list]
    hip_y = np.array(hip_y)
    if np.all(np.isnan(hip_y)) or np.nanstd(hip_y) == 0:
        return {"pose_coverage_ratio": round(coverage, 3)}
    hip_y = (hip_y - np.nanmean(hip_y)) / (np.nanstd(hip_y) + 1e-8)
    peaks, _ = find_peaks(-hip_y, distance=5, height=0.3)
    reps = len(peaks)
    depth = float(np.nanmax(-hip_y)) if reps > 0 else None
    return {
        "pose_coverage_ratio": round(coverage, 3),
        "pushup_reps": reps,
        "pushup_depth": depth,
    }

def assess_discus_metrics(keypoints_list, frames):
    coverage = pose_coverage_ratio(keypoints_list)
    lw, rw = wrist_positions_pixels_all(keypoints_list, frames)
    lw_s, rw_s = compute_speeds(lw), compute_speeds(rw)
    speeds = np.concatenate([lw_s, rw_s])
    max_speed = float(np.nanmax(speeds)) if len(speeds) > 0 and np.any(~np.isnan(speeds)) else None
    spin_range = None
    if keypoints_list and len(keypoints_list) > 0:
        mid_idx = len(keypoints_list) // 2
        if mid_idx < len(keypoints_list) and keypoints_list[mid_idx] is not None:
            lm = keypoints_list[mid_idx]
            lhip = lm[mp_pose.PoseLandmark.LEFT_HIP.value][:2]
            rhip = lm[mp_pose.PoseLandmark.RIGHT_HIP.value][:2]
            spin_range = float(np.linalg.norm(rhip - lhip))
    return {
        "pose_coverage_ratio": round(coverage, 3),
        "max_wrist_speed_px_per_frame": max_speed,
        "hip_rotation_range_px": spin_range,
    }

def assess_highjump_metrics(keypoints_list, frames):
    coverage = pose_coverage_ratio(keypoints_list)
    hip_y = [lm[mp_pose.PoseLandmark.LEFT_HIP.value][1] if lm is not None else np.nan for lm in keypoints_list]
    hip_y = np.array(hip_y)
    hip_disp = np.nanmax(hip_y) - np.nanmin(hip_y) if len(hip_y) > 0 and not np.all(np.isnan(hip_y)) else None
    takeoff_angle = None
    if keypoints_list and len(keypoints_list) > 0:
        mid_idx = len(keypoints_list) // 2
        if mid_idx < len(keypoints_list) and keypoints_list[mid_idx] is not None:
            lm = keypoints_list[mid_idx]
            hip = lm[mp_pose.PoseLandmark.LEFT_HIP.value][:2]
            knee = lm[mp_pose.PoseLandmark.LEFT_KNEE.value][:2]
            ankle = lm[mp_pose.PoseLandmark.LEFT_ANKLE.value][:2]
            v1, v2 = knee - hip, ankle - knee
            cosang = np.dot(v1, v2) / (np.linalg.norm(v1)*np.linalg.norm(v2) + 1e-8)
            takeoff_angle = float(np.degrees(np.arccos(np.clip(cosang, -1, 1))))
    return {
        "pose_coverage_ratio": round(coverage, 3),
        "hip_vertical_displacement": hip_disp,
        "takeoff_angle_deg": takeoff_angle,
    }

def generate_report(sport, metrics):
    score = 0
    if sport == "Javelin Throw":
        if metrics.get("release_angle_deg") and 30 <= metrics["release_angle_deg"] <= 36:
            score += 4
        if metrics.get("max_wrist_speed_px_per_frame"):
            score += 3
        score += 3 * metrics["pose_coverage_ratio"]
    elif sport == "Table Tennis":
        score += min(4, metrics.get("rally_count", 0)/2)
        if metrics.get("peak_wrist_speed_px", 0) > metrics.get("avg_wrist_speed_px", 1)*1.5:
            score += 2
        score += 4 * metrics["pose_coverage_ratio"]
    elif sport == "Archery":
        if 0.9 <= metrics.get("max_draw_ratio", 0) <= 1.3:
            score += 5
        score += 5 * metrics["pose_coverage_ratio"]
    elif sport == "Push-ups":
        score += min(6, metrics.get("pushup_reps", 0) * 0.5)
        if metrics.get("pushup_depth", 0) and metrics["pushup_depth"] > 0.5:
            score += 2
        score += 2 * metrics["pose_coverage_ratio"]
    elif sport == "Discus Throw":
        if metrics.get("max_wrist_speed_px_per_frame"):
            score += 5
        if metrics.get("hip_rotation_range_px"):
            score += 3
        score += 2 * metrics["pose_coverage_ratio"]
    elif sport == "High Jump":
        if metrics.get("hip_vertical_displacement"):
            score += min(6, metrics["hip_vertical_displacement"] / 50)
        if metrics.get("takeoff_angle_deg") and 70 <= metrics["takeoff_angle_deg"] <= 80:
            score += 3
        score += 1 * metrics["pose_coverage_ratio"]
    return round(score, 1)

def assess_video(video_path):
    try:
        predicted = classify_action(video_path)
        keypoints, frames = extract_keypoints_from_video(video_path)
        
        metrics = {}
        sport = "Unknown"
        
        if "push" in predicted.lower():
            metrics = assess_pushups_metrics(keypoints, frames)
            sport = "Push-ups"
        elif "discus" in predicted.lower():
            metrics = assess_discus_metrics(keypoints, frames)
            sport = "Discus Throw"
        elif "high jump" in predicted.lower():
            metrics = assess_highjump_metrics(keypoints, frames)
            sport = "High Jump"
        elif "javelin" in predicted.lower():
            metrics = assess_javelin_metrics(keypoints, frames)
            sport = "Javelin Throw"
        elif "table tennis" in predicted.lower() or "ping pong" in predicted.lower():
            metrics = assess_table_tennis_metrics(keypoints, frames)
            sport = "Table Tennis"
        elif "archery" in predicted.lower():
            metrics = assess_archery_metrics(keypoints, frames)
            sport = "Archery"
        else:
            return {
                "error": f"Sport '{predicted}' not supported for assessment.",
                "predictedAction": predicted,
                "metrics": {},
                "finalRating": 0,
                "success": False
            }

        final_rating = generate_report(sport, metrics)
        
        return {
            "predictedAction": sport,
            "metrics": metrics,
            "finalRating": final_rating,
            "success": True
        }
        
    except Exception as e:
        return {
            "error": str(e),
            "success": False
        }