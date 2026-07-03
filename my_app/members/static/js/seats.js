const seats = document.querySelectorAll('.seat');

seats.forEach(seat => {

    seat.addEventListener('click', () => {

        if(!seat.classList.contains('booked-seat')){

            seat.classList.toggle('selected-seat');

        }

    });

});