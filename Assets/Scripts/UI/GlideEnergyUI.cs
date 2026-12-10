using UnityEngine;
using UnityEngine.UI;
using XingYueYouChai.Player;

namespace XingYueYouChai.UI
{
    /// <summary>
    /// 把玩家当前滑翔能量显示在填充式能量条上。
    /// </summary>
    public sealed class GlideEnergyUI : MonoBehaviour
    {
        [SerializeField] private PlayerMotor player;
        [SerializeField] private Image energyFill;

        private void OnEnable()
        {
            if (player == null)
            {
                return;
            }

            player.GlideEnergyChanged += UpdateEnergy;
            UpdateEnergy(player.CurrentGlideEnergy, player.MaximumGlideEnergy);
        }

        private void OnDisable()
        {
            if (player != null)
            {
                player.GlideEnergyChanged -= UpdateEnergy;
            }
        }

        private void UpdateEnergy(float currentEnergy, float maximumEnergy)
        {
            if (energyFill != null)
            {
                energyFill.fillAmount = maximumEnergy > 0f
                    ? currentEnergy / maximumEnergy
                    : 0f;
            }
        }
    }
}
