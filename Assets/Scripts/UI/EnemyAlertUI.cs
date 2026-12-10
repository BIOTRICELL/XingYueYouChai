using UnityEngine;
using XingYueYouChai.Enemy;

namespace XingYueYouChai.UI
{
    /// <summary>
    /// 机械鸟发现玩家时，在头上显示警觉图标。
    /// </summary>
    public sealed class EnemyAlertUI : MonoBehaviour
    {
        [SerializeField] private AutomatonBirdController enemy;
        [SerializeField] private GameObject alertIcon;

        private void OnEnable()
        {
            if (enemy == null)
            {
                return;
            }

            enemy.AlertChanged += ShowAlert;
            ShowAlert(enemy.IsAlerted);
        }

        private void OnDisable()
        {
            if (enemy != null)
            {
                enemy.AlertChanged -= ShowAlert;
            }
        }

        private void ShowAlert(bool shouldShow)
        {
            alertIcon.SetActive(shouldShow);
        }
    }
}
