using System;
using UnityEngine;

namespace XingYueYouChai.Player
{
    /// <summary>
    /// 保存玩家的生命值，并负责处理受伤和死亡。
    /// </summary>
    public sealed class PlayerHealth : MonoBehaviour
    {
        [SerializeField] private int maximumHealth = 5;
        [SerializeField] private float damageInterval = 0.6f;

        private PlayerMotor motor;
        private Rigidbody2D body;
        private float nextDamageTime;

        public event Action<int, int> HealthChanged;
        public event Action Died;

        public int CurrentHealth { get; private set; }
        public int MaximumHealth => maximumHealth;
        public bool IsDead => CurrentHealth <= 0;

        private void Awake()
        {
            motor = GetComponent<PlayerMotor>();
            body = GetComponent<Rigidbody2D>();
            CurrentHealth = maximumHealth;
        }

        private void Start()
        {
            // 场景中所有对象完成初始化后，主动发送一次初始生命值。
            // 这样 UI 无需等待玩家第一次受伤就能正确显示爱心。
            HealthChanged?.Invoke(CurrentHealth, maximumHealth);
        }

        /// <summary>
        /// 让玩家损失指定数量的生命值。
        /// </summary>
        public void TakeDamage(int amount)
        {
            if (amount <= 0 || IsDead || Time.time < nextDamageTime)
            {
                return;
            }

            CurrentHealth = Mathf.Max(0, CurrentHealth - amount);
            nextDamageTime = Time.time + damageInterval;
            HealthChanged?.Invoke(CurrentHealth, maximumHealth);

            if (IsDead)
            {
                Die();
            }
        }

        private void Die()
        {
            // 生命耗尽后停止玩家和整个游戏世界。
            motor.SetMovementLocked(true);
            body.velocity = Vector2.zero;
            Died?.Invoke();
            Time.timeScale = 0f;
        }

        private void OnDestroy()
        {
            // 停止运行或重新加载场景时恢复正常时间。
            if (IsDead)
            {
                Time.timeScale = 1f;
            }
        }
    }
}
