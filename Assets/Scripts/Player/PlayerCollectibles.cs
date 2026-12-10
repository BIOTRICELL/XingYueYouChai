using System;
using UnityEngine;

namespace XingYueYouChai.Player
{
    /// <summary>
    /// 记录玩家已经收集的物品数量。
    /// </summary>
    public sealed class PlayerCollectibles : MonoBehaviour
    {
        public event Action<int> EnergyShardCountChanged;

        public int EnergyShardCount { get; private set; }

        public void AddEnergyShard()
        {
            EnergyShardCount++;
            EnergyShardCountChanged?.Invoke(EnergyShardCount);
        }
    }
}
