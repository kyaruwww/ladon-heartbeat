"""Tiny local demo for HEARTBEAT."""

from .engine import HeartbeatEngine


def main() -> None:
    engine = HeartbeatEngine()
    print("HEARTBEAT v0.1")
    print(engine.status())
    print("输入消息，输入 /status 查看状态，输入 /quit 退出。")
    while True:
        message = input("你 > ").strip()
        if message == "/quit":
            break
        if message == "/status":
            print(engine.status())
            continue
        engine.observe(message)
        print(f"Ladon > 我记下了。当前状态：{engine.state.mood}")


if __name__ == "__main__":
    main()
