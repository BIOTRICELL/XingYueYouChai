using UnityEngine;
using UnityEngine.UI;

namespace XingYueYouChai.Player
{
    /// <summary>
    /// 把玩家生命值同步到场景 Canvas 中的五颗爱心。
    /// </summary>
    public sealed class PlayerHealthUI : MonoBehaviour
    {
        [SerializeField] private PlayerHealth playerHealth;
        [SerializeField] private Image[] heartImages;
        [SerializeField] private GameObject gameOverPanel;

        private void Awake()
        {
            if (playerHealth == null)
            {
                playerHealth = FindFirstObjectByType<PlayerHealth>();
            }
        }

        private void OnEnable()
        {
            if (playerHealth == null)
            {
                Debug.LogError("PlayerHealthUI 没有找到玩家生命组件。", this);
                return;
            }

            playerHealth.HealthChanged += UpdateHearts;
            playerHealth.Died += ShowGameOver;
            UpdateHearts(playerHealth.CurrentHealth, playerHealth.MaximumHealth);

            if (gameOverPanel != null)
            {
                gameOverPanel.SetActive(false);
            }
        }

        private void OnDisable()
        {
            if (playerHealth == null)
            {
                return;
            }

            playerHealth.HealthChanged -= UpdateHearts;
            playerHealth.Died -= ShowGameOver;
        }

        private void UpdateHearts(int currentHealth, int maximumHealth)
        {
            for (int i = 0; i < heartImages.Length; i++)
            {
                // 每损失一点生命，就隐藏最右侧的一颗爱心。
                heartImages[i].enabled = i < currentHealth;
            }
        }

        private void ShowGameOver()
        {
            if (gameOverPanel != null)
            {
                gameOverPanel.SetActive(true);
            }
        }
    }
}
