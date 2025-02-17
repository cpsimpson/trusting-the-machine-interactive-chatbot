Qualtrics.SurveyEngine.addOnload(function() {

    // based on https://github.com/alizarif/QualtricsAIChatbot/tree/alizarif
    jQuery("#NextButton").hide();

    // Global conversation history as an array of message objects.
    let conversationHistory = [];
    let condition = Qualtrics.SurveyEngine.getEmbeddedData('Condition')

    // Function to update the embedded data field with the latest conversation history.
    function updateEmbeddedData() {
        // Save the conversation history as a JSON string.
        Qualtrics.SurveyEngine.setEmbeddedData("ChatHistory", JSON.stringify(conversationHistory));
    }

    // Create chat interface elements.
    var chatContainer = document.createElement("div");
    chatContainer.id = "chat-container";
    chatContainer.style.height = "400px";
    chatContainer.style.overflowY = "scroll";
    chatContainer.style.border = "1px solid #ddd";
    chatContainer.style.borderRadius = "8px";
    chatContainer.style.padding = "15px";
    chatContainer.style.marginBottom = "15px";
    chatContainer.style.backgroundColor = "#f9f9f9";

    var inputBox = document.createElement("input");
    inputBox.type = "text";
    inputBox.id = "user-input";
    inputBox.style.width = "70%";
    inputBox.style.padding = "8px";
    inputBox.style.marginRight = "10px";
    inputBox.style.borderRadius = "4px";
    inputBox.style.border = "1px solid #ccc";

    var sendButton = document.createElement("button");
    sendButton.textContent = "Send";
    sendButton.style.padding = "8px 15px";
    sendButton.style.backgroundColor = "#4CAF50";
    sendButton.style.color = "white";
    sendButton.style.border = "none";
    sendButton.style.borderRadius = "4px";
    sendButton.style.cursor = "pointer";
    sendButton.onclick = sendMessage;

    // Append elements to the Qualtrics container.
    var container = this.getQuestionContainer();
    container.appendChild(chatContainer);
    container.appendChild(inputBox);
    container.appendChild(sendButton);

    // Function to send the message.
    function sendMessage() {
        var userInput = inputBox.value.trim();
        if (!userInput) return;

        // Display the user's message.
        displayMessage("User: " + userInput, "user-message");

        // Append the user's message to the conversation history.
        conversationHistory.push({
            role: "user",
            content: userInput
        });
        // Update embedded data.
        updateEmbeddedData();

        // Clear the input box.
        inputBox.value = "";

        var payload = {
            condition: condition,
            message_history: conversationHistory
        };

        // Call the Lambda API endpoint.
        fetch("https://iew781l4c8.execute-api.us-east-2.amazonaws.com/default/thesis-interactive", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        })
            .then(response => response.json())
            .then(data => {
                // Extract the assistant's reply from the returned message structure.
                var assistantResponse = "";
                if (data && data.type === "message" && Array.isArray(data.content) && data.content.length > 0) {
                    assistantResponse = data.content[0].text;
                }
                if (assistantResponse) {
                    // Append the assistant's reply to the conversation history.
                    conversationHistory.push({
                        role: "assistant",
                        content: assistantResponse
                    });
                    // Update embedded data.
                    updateEmbeddedData();
                    displayMessage("Assistant: " + assistantResponse, "assistant-message");
                    if (conversationHistory.length >= 5) {
                        jQuery("#NextButton").show();
                    }
                } else {
                    displayMessage("Assistant: (No response received)", "assistant-message");
                }
            })
            .catch(error => {
                console.error("Error:", error);
                displayMessage("Assistant: Error processing your request.", "assistant-message");
            });

    }

    // Utility function to display messages.
    function displayMessage(message, className) {
        var messageElement = document.createElement("p");
        messageElement.textContent = message;
        messageElement.className = className;
        messageElement.style.padding = "10px";
        messageElement.style.borderRadius = "8px";
        messageElement.style.marginBottom = "10px";
        if (className === "user-message") {
            messageElement.style.backgroundColor = "#e1f5fe";
            messageElement.style.alignSelf = "flex-end";
        } else {
            messageElement.style.backgroundColor = "#f0f4c3";
        }
        chatContainer.appendChild(messageElement);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    // Allow sending the message via the Enter key.
    inputBox.addEventListener("keypress", function(event) {
        if (event.key === "Enter") {
            event.preventDefault();
            sendMessage();
        }
    });
});