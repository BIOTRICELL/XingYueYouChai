using UnityEngine;
using XingYueYouChai.Player;

namespace XingYueYouChai.Interaction
{
    /// <summary>
    /// 挂在敌人或陷阱的伤害碰撞体上。
    /// 玩家进入碰撞范围时会受到一次伤害。
    /// </summary>
    public sealed class DamageArea : MonoBehaviour
    {
        [SerializeField] private int damage = 1;

        private void OnTriggerEnter2D(Collider2D other)
        {
            // 忽略玩家身上的交互感应圈，只检测玩家的实体碰撞体。
            if (other.isTrigger)
            {
                return;
            }

            PlayerHealth playerHealth = other.GetComponentInParent<PlayerHealth>();
            if (playerHealth != null)
            {
                playerHealth.TakeDamage(damage);
            }
        }
    }
}
