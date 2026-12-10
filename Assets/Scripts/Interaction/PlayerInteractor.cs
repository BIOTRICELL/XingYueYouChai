using System;
using System.Collections.Generic;
using UnityEngine;
using XingYueYouChai.Input;
using XingYueYouChai.Player;

namespace XingYueYouChai.Interaction
{
    [RequireComponent(typeof(Collider2D))]
    public sealed class PlayerInteractor : MonoBehaviour
    {
        // 记录进入感应范围的交互对象，按 E 时选择距离最近的一个。
        private readonly List<IInteractable> nearbyTargets = new List<IInteractable>();

        private PlayerInputReader input;
        private PlayerAnimation playerAnimation;

        public event Action<IInteractable> TargetChanged;

        public IInteractable CurrentTarget { get; private set; }

        private void Awake()
        {
            input = GetComponentInParent<PlayerInputReader>();
            playerAnimation = GetComponentInParent<PlayerAnimation>();

            Collider2D sensor = GetComponent<Collider2D>();
            sensor.isTrigger = true;
        }

        private void OnEnable()
        {
            if (input != null)
            {
                input.InteractPressed += InteractWithNearest;
            }
        }

        private void OnDisable()
        {
            if (input != null)
            {
                input.InteractPressed -= InteractWithNearest;
            }

            nearbyTargets.Clear();
            SetCurrentTarget(null);
        }

        private void Update()
        {
            UpdateCurrentTarget();
        }

        private void OnTriggerEnter2D(Collider2D other)
        {
            AddTarget(other);
        }

        private void OnTriggerStay2D(Collider2D other)
        {
            AddTarget(other);
        }

        private void OnTriggerExit2D(Collider2D other)
        {
            IInteractable target = FindInteractable(other);
            if (target != null)
            {
                nearbyTargets.Remove(target);
                UpdateCurrentTarget();
            }
        }

        private void AddTarget(Collider2D other)
        {
            IInteractable target = FindInteractable(other);
            if (target != null && !nearbyTargets.Contains(target))
            {
                nearbyTargets.Add(target);
                UpdateCurrentTarget();
            }
        }

        private void InteractWithNearest()
        {
            UpdateCurrentTarget();

            if (CurrentTarget != null)
            {
                CurrentTarget.Interact(this);
            }
        }

        private void UpdateCurrentTarget()
        {
            IInteractable nearest = null;
            float nearestDistance = float.PositiveInfinity;

            for (int i = nearbyTargets.Count - 1; i >= 0; i--)
            {
                IInteractable target = nearbyTargets[i];

                // 对象被销毁后要先从列表中清除，避免访问失效引用。
                if (!(target is MonoBehaviour behaviour) || behaviour == null)
                {
                    nearbyTargets.RemoveAt(i);
                    continue;
                }

                if (!target.CanInteract)
                {
                    continue;
                }

                float distance = (behaviour.transform.position - transform.position).sqrMagnitude;
                if (distance < nearestDistance)
                {
                    nearestDistance = distance;
                    nearest = target;
                }
            }

            SetCurrentTarget(nearest);
        }

        private void SetCurrentTarget(IInteractable target)
        {
            if (ReferenceEquals(CurrentTarget, target))
            {
                return;
            }

            CurrentTarget = target;
            TargetChanged?.Invoke(CurrentTarget);
        }

        public void PlayDeliveryAnimation()
        {
            playerAnimation?.PlayDelivery();
        }

        private static IInteractable FindInteractable(Collider2D other)
        {
            // 碰撞体可能放在交互对象的子物体上，因此需要逐级向父物体查找。
            Transform current = other.transform;
            while (current != null)
            {
                MonoBehaviour[] behaviours = current.GetComponents<MonoBehaviour>();
                foreach (MonoBehaviour behaviour in behaviours)
                {
                    if (behaviour is IInteractable interactable)
                    {
                        return interactable;
                    }
                }

                current = current.parent;
            }

            return null;
        }
    }
}
