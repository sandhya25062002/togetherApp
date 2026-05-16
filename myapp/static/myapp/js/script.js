
if (localStorage.getItem('darkMode') === 'true') {
    document.body.classList.add('dark-mode');
}

document.addEventListener('DOMContentLoaded', () => {

    // Like Button Interaction
    const likeBtns = document.querySelectorAll('.action-btn.like-btn');
    likeBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            this.classList.toggle('active');
            const icon = this.querySelector('i');
            if (this.classList.contains('active')) {
                icon.classList.remove('ph-heart');
                icon.classList.add('ph-heart-fill');
                icon.style.color = 'var(--accent)';
            } else {
                icon.classList.remove('ph-heart-fill');
                icon.classList.add('ph-heart');
                icon.style.color = '';
            }
        });
    });

    // Chat Item selection (Mobile mock)
    const chatItems = document.querySelectorAll('.chat-item');
    if (chatItems.length > 0) {
        chatItems.forEach(item => {
            item.addEventListener('click', () => {
                chatItems.forEach(c => c.classList.remove('active'));
                item.classList.add('active');
                
                // For mobile, we might want to hide list and show window here
                if(window.innerWidth <= 768) {
                    const chatList = document.querySelector('.chat-list');
                    const chatWindow = document.querySelector('.chat-window');
                    if(chatList && chatWindow) {
                        chatList.style.display = 'none';
                        chatWindow.style.display = 'flex';
                    }
                }
            });
        });
    }


   
});
