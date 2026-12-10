using UnityEngine;
using UnityEngine.UI;
using XingYueYouChai.Player;

namespace XingYueYouChai.UI
{
    /// <summary>
    /// 显示玩家已经收集的能量星屑数量。
    /// </summary>
    public sealed class EnergyShardCounterUI : MonoBehaviour
    {
        [SerializeField] private PlayerCollectibles playerCollectibles;
        [SerializeField] private Text countText;

        private void OnEnable()
        {
            if (playerCollectibles == null)
            {
                return;
            }

            playerCollectibles.EnergyShardCountChanged += UpdateCount;
            UpdateCount(playerCollectibles.EnergyShardCount);
        }

        private void OnDisable()
        {
            if (playerCollectibles != null)
            {
                playerCollectibles.EnergyShardCountChanged -= UpdateCount;
            }
        }

        private void UpdateCount(int count)
        {
            if (countText != null)
            {
                countText.text = "× " + count;
            }
        }
    }
}
