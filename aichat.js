Qualtrics.SurveyEngine.addOnload(function() {

  // Hide NextButton initially.
  jQuery("#NextButton").hide();

  // Global conversation history.
  let conversationHistory = [];
  let condition = Qualtrics.SurveyEngine.getEmbeddedData('Condition');

  // Save the conversation history to embedded data.
  function updateEmbeddedData() {
    Qualtrics.SurveyEngine.setEmbeddedData("ChatHistory", JSON.stringify(conversationHistory));
  }

  // Create a wrapper box for the entire chat area.
  var chatBox = document.createElement("div");
  chatBox.id = "chat-box";
  chatBox.style.border = "1px solid #ddd";
  chatBox.style.borderRadius = "8px";
  chatBox.style.padding = "15px";
  chatBox.style.backgroundColor = "#f9f9f9";
  chatBox.style.marginBottom = "15px";

  // Create chat container using the CSS class from affective.html.
  var chatContainer = document.createElement("div");
  chatContainer.id = "chat-container";
  chatContainer.classList.add("chat-container");
  chatContainer.style.height = "400px";
  chatContainer.style.overflowY = "scroll";

  // Create hint text.
  var hintText = document.createElement("p");
  hintText.textContent = "Type your message in the box below and click Send.";
  hintText.style.fontStyle = "italic";
  hintText.style.marginBottom = "10px";

  // Create the input field.
  var inputBox = document.createElement("input");
  inputBox.type = "text";
  inputBox.id = "user-input";
  inputBox.placeholder = "Type your message here...";
  inputBox.style.width = "70%";
  inputBox.style.padding = "8px";
  inputBox.style.marginRight = "10px";
  inputBox.style.borderRadius = "4px";
  inputBox.style.border = "1px solid #ccc";

  // Create the send button.
  var sendButton = document.createElement("button");
  sendButton.textContent = "Send";
  sendButton.style.padding = "8px 15px";
  sendButton.style.backgroundColor = "#4CAF50";
  sendButton.style.color = "white";
  sendButton.style.border = "none";
  sendButton.style.borderRadius = "4px";
  sendButton.style.cursor = "pointer";
  sendButton.onclick = sendMessage;

  // Create a container for the input and button.
  var inputContainer = document.createElement("div");
  // Center the input container horizontally.
  inputContainer.style.display = "flex";
  inputContainer.style.justifyContent = "center";
  inputContainer.appendChild(inputBox);
  inputContainer.appendChild(sendButton);

  // Append hint text, chatContainer, and inputContainer to chatBox.
  chatBox.appendChild(hintText);
  chatBox.appendChild(chatContainer);
  chatBox.appendChild(inputContainer);

  // Append the chatBox to the Qualtrics container.
  var container = this.getQuestionContainer();
  container.appendChild(chatBox);

  // Function to send a message.
  function sendMessage() {
    var userInput = inputBox.value.trim();
    if (!userInput) return;

    // Display user's message.
    displayMessage(userInput, "user-message");

    // Add to conversation history.
    conversationHistory.push({
      role: "user",
      content: userInput
    });
    updateEmbeddedData();
    inputBox.value = "";

    var payload = {
      condition: condition,
      message_history: conversationHistory
    };

    // Call the Lambda API.
    fetch("https://iew781l4c8.execute-api.us-east-2.amazonaws.com/default/thesis-interactive", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(payload)
    })
    .then(response => response.json())
    .then(data => {
      var assistantResponse = "";
      if (data && data.type === "message" && Array.isArray(data.content) && data.content.length > 0) {
        assistantResponse = data.content[0].text;
      }
      if (assistantResponse) {
        conversationHistory.push({
          role: "assistant",
          content: assistantResponse
        });
        updateEmbeddedData();
        displayMessage(assistantResponse, "assistant-message");
        if (conversationHistory.length >= 5) {
          jQuery("#NextButton").show();
        }
      } else {
        displayMessage("(No response received)", "assistant-message");
      }
    })
    .catch(error => {
      console.error("Error:", error);
      displayMessage("Error processing your request.", "assistant-message");
    });
  }

  // Function to display a message using the affective.html structure.
  function displayMessage(message, type) {
    var messageContainer = document.createElement("div");
    messageContainer.classList.add("chat-message");

    if (type === "user-message") {
      messageContainer.classList.add("left", "speaker-1A");

      var iconDiv = document.createElement("div");
      iconDiv.className = "user-icon";
      var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      svg.setAttribute("width", "64");
      svg.setAttribute("height", "64");
      var useElem = document.createElementNS("http://www.w3.org/2000/svg", "use");
      useElem.setAttributeNS("http://www.w3.org/1999/xlink", "xlink:href", "#human-icon");
      svg.appendChild(useElem);
      iconDiv.appendChild(svg);
      var em = document.createElement("em");
      em.textContent = "You";
      iconDiv.appendChild(em);

      var bubbleDiv = document.createElement("div");
      bubbleDiv.classList.add("chat-bubble", "triangle-border", "left");
      var p = document.createElement("p");
      p.textContent = message;
      bubbleDiv.appendChild(p);

      messageContainer.appendChild(iconDiv);
      messageContainer.appendChild(bubbleDiv);
    } else {
      messageContainer.classList.add("right", "speaker-1B");

      var bubbleDiv = document.createElement("div");
      bubbleDiv.classList.add("chat-bubble", "triangle-border", "right");
      var p = document.createElement("p");
      p.textContent = message;
      bubbleDiv.appendChild(p);

      var iconDiv = document.createElement("div");
      iconDiv.className = "user-icon";
      var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      svg.setAttribute("width", "64");
      svg.setAttribute("height", "64");
      var useElem = document.createElementNS("http://www.w3.org/2000/svg", "use");
      useElem.setAttributeNS("http://www.w3.org/1999/xlink", "xlink:href", "#ai-icon");
      svg.appendChild(useElem);
      iconDiv.appendChild(svg);
      var em = document.createElement("em");
      em.textContent = "Author";
      iconDiv.appendChild(em);

      messageContainer.appendChild(bubbleDiv);
      messageContainer.appendChild(iconDiv);
    }

    chatContainer.appendChild(messageContainer);
    chatContainer.scrollTop = chatContainer.scrollHeight;
  }

  // Support sending a message by pressing the Enter key.
  inputBox.addEventListener("keypress", function(event) {
    if (event.key === "Enter") {
      event.preventDefault();
      sendMessage();
    }
  });
});