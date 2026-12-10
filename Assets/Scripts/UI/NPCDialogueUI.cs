using UnityEngine;
using UnityEngine.UI;
using XingYueYouChai.Interaction;

namespace XingYueYouChai.UI
{
    /// <summary>
    /// 在 Guide 头上显示当前对话内容。
    /// </summary>
    public sealed class NPCDialogueUI : MonoBehaviour
    {
        [SerializeField] private GuideInteraction guide;
        [SerializeField] private GameObject dialoguePanel;
        [SerializeField] private Text dialogueText;

        private void OnEnable()
        {
            if (guide == null)
            {
                return;
            }

            guide.DialogueLineChanged += ShowLine;
            guide.DialogueEnded += HideDialogue;
            HideDialogue();
        }

        private void OnDisable()
        {
            if (guide != null)
            {
                guide.DialogueLineChanged -= ShowLine;
                guide.DialogueEnded -= HideDialogue;
            }
        }

        private void ShowLine(string line)
        {
            dialogueText.text = line;
            dialoguePanel.SetActive(true);
        }

        private void HideDialogue()
        {
            dialoguePanel.SetActive(false);
        }
    }
}
