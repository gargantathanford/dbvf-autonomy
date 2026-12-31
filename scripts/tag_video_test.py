"""Live AprilTag test: detect tag36h11 in camera video frames, as the flight code will see them."""

import argparse
import time

import cv2
from libcamera import controls
from picamera2 import Picamera2
from pupil_apriltags import Detector


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect tag36h11 in live video frames.")
    parser.add_argument("--width", type=int, default=2304, help="frame width, px")
    parser.add_argument("--height", type=int, default=1296, help="frame height, px")
    parser.add_argument("--frames", type=int, default=100, help="number of frames to test")
    parser.add_argument("--lens", type=float, default=0.11, help="focus, dioptres = 1 / distance in m")
    parser.add_argument("--decimate", type=float, default=2.0, help="detector quad_decimate")
    parser.add_argument("--save", type=int, default=3, help="save the first N frames as PNG")
    parser.add_argument("--tag", default="test", help="name part for saved frames")
    args = parser.parse_args()

    cam = Picamera2()
    config = cam.create_video_configuration(main={"size": (args.width, args.height), "format": "YUV420"})
    cam.configure(config)
    cam.set_controls({"AfMode": controls.AfModeEnum.Manual, "LensPosition": args.lens})
    cam.start()
    time.sleep(1.0)  # let exposure settle
    meta = cam.capture_metadata()
    print("sensor:", cam.camera_configuration()["sensor"])
    print("ScalerCrop (FOV on sensor):", meta.get("ScalerCrop"), " ExposureTime us:", meta.get("ExposureTime"))

    detector = Detector(families="tag36h11", quad_decimate=args.decimate)
    found = 0
    detect_ms = []
    start = time.time()
    for i in range(args.frames):
        yuv = cam.capture_array("main")
        gray = yuv[: args.height, : args.width]  # Y plane of YUV420 = grayscale image
        t = time.time()
        tags = detector.detect(gray)
        detect_ms.append((time.time() - t) * 1000)
        if tags:
            found += 1
            edge = abs(tags[0].corners[0][0] - tags[0].corners[1][0])
            print(f"frame {i:3d}: id={tags[0].tag_id} edge={edge:.0f} px center=({tags[0].center[0]:.0f}, {tags[0].center[1]:.0f}) detect={detect_ms[-1]:.0f} ms")
        else:
            print(f"frame {i:3d}: no tag  detect={detect_ms[-1]:.0f} ms")
        if i < args.save:
            cv2.imwrite(f"{args.tag}_{args.width}x{args.height}_{i}.png", gray)
    elapsed = time.time() - start
    cam.stop()
    print(f"\nFOUND {found}/{args.frames} frames ({100 * found / args.frames:.0f}%)")
    print(f"detect time: mean {sum(detect_ms) / len(detect_ms):.0f} ms, max {max(detect_ms):.0f} ms")
    print(f"loop rate: {args.frames / elapsed:.1f} frames/s")


if __name__ == "__main__":
    main()