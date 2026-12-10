using System;
using System.Collections.Generic;
using UnityEngine;
using XingYueYouChai.Player;

namespace XingYueYouChai.Interaction
{
    /// <summary>
    /// 控制向导的朝向、打招呼和简单对话。
    /// </summary>
    public sealed class GuideInteraction : MonoBehaviour, IInteractable
    {
        private static readonly int Greet = Animator.StringToHash("Greet");
        private static readonly int Speak = Animator.StringToHash("Speak");

        [SerializeField]
        private string[] dialogueLines =
        {
            "你好，年轻的邮差！欢迎来到星跃驿站。",
            "这封信要送到山坡另一侧那座亮着蓝灯的邮箱。",
            "前面的平台很高，可以借助喷气口和滑翔能力通过。",
            "沿着星屑指引前进吧，祝你投递顺利！"
        };

        // Guide 可能同时接触玩家本体和交互感应圈，因此用集合避免重复计数。
        private readonly HashSet<Collider2D> playerColliders = new HashSet<Collider2D>();

        private Animator animator;
        private SpriteRenderer spriteRenderer;
        private PlayerMotor player;
        private int dialogueIndex;
        private bool isTalking;

        public bool CanInteract => player != null && playerColliders.Count > 0;
        public string InteractionPrompt => "交谈";

        public event Action<string> DialogueLineChanged;
        public event Action DialogueEnded;
        public event Action<GuideInteraction> Greeted;

        private void Awake()
        {
            animator = GetComponent<Animator>();
            spriteRenderer = GetComponent<SpriteRenderer>();
            player = FindFirstObjectByType<PlayerMotor>();
        }

        private void Update()
        {
            FacePlayer();
        }

        private void FacePlayer()
        {
            if (player == null)
            {
                return;
            }

            float direction = player.transform.position.x - transform.position.x;
            if (Mathf.Abs(direction) > 0.01f)
            {
                // 当前 Guide 素材默认朝右，玩家在左侧时进行水平翻转。
                spriteRenderer.flipX = direction < 0f;
            }
        }

        private void OnTriggerEnter2D(Collider2D other)
        {
            PlayerMotor enteredPlayer = other.GetComponentInParent<PlayerMotor>();
            if (enteredPlayer == null)
            {
                return;
            }

            player = enteredPlayer;

            // 第一个玩家碰撞体进入时只播放一次招手动画。
            if (playerColliders.Count == 0)
            {
                animator.SetTrigger(Greet);
                Greeted?.Invoke(this);
            }

            playerColliders.Add(other);
        }

        private void OnTriggerExit2D(Collider2D other)
        {
            playerColliders.Remove(other);

            if (playerColliders.Count == 0)
            {
                EndDialogue();
            }
        }

        public void Interact(PlayerInteractor interactor)
        {
            if (!CanInteract || dialogueLines.Length == 0)
            {
                return;
            }

            if (!isTalking)
            {
                isTalking = true;
                dialogueIndex = 0;
                player.SetMovementLocked(true);
            }

            // 最后一句会保留在对话框中，再按一次 E 才结束对话。
            if (dialogueIndex >= dialogueLines.Length)
            {
                EndDialogue();
                return;
            }

            // 每按一次 E，播放一次说话动画并输出下一句。
            animator.SetTrigger(Speak);
            string currentLine = dialogueLines[dialogueIndex];
            DialogueLineChanged?.Invoke(currentLine);
            Debug.Log("[Guide] " + currentLine, this);
            dialogueIndex++;
        }

        private void EndDialogue()
        {
            if (isTalking)
            {
                player?.SetMovementLocked(false);
            }

            isTalking = false;
            dialogueIndex = 0;
            DialogueEnded?.Invoke();
        }

        private void OnDisable()
        {
            EndDialogue();
            playerColliders.Clear();
        }
    }
}
